# -- coding: utf-8 --**
from django.utils import timezone
from django.shortcuts import render,HttpResponse
from django.shortcuts import get_object_or_404
from RongeCity_app.models import *
from PowerMarket_app.models import *
from LongLadder_app.models import *
from CreativeBroker_app.models import *
from FitnessDM_app.models import *
from Users.models import *
from Treasury_app.models import *
import json
import datetime
import time
import os
import openpyxl as pyx
import requests
import random
import uuid
import hashlib
import pytz
from Sector_app.models import *
from django.db.models import Q
# 安全解析
import ast
import re
from django.views.decorators.csrf import csrf_protect,csrf_exempt
from django.middleware.csrf import get_token
from django.middleware import csrf
from django.db import transaction
from django.http import JsonResponse

# 文件存储
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from urllib.parse import quote
from uuid import UUID
#LLM
from typing import Dict, List, Optional
import ollama
from django.http import StreamingHttpResponse,JsonResponse

import uuid
from collections import defaultdict
from collections import OrderedDict

import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter

from pathlib import Path
import PyPDF2
from docx import Document
import textract  # 需要安装 textract 和依赖库

from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder
import jieba
from pathlib import Path
import fitz  # PyMuPDF
from PIL import Image
import io
import numpy as np
from typing import List, Dict, Tuple, Optional
import re

rseq = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z', 0, 1, 2, 3, 4, 5, 6, 7, 8, 9]

# Create your views here.
class ComplexEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime.datetime):
            return obj.strftime('%Y-%m-%d %H:%M:%S')
        if isinstance(obj, UUID):
            return str(obj)  # 将 UUID 转换为字符串
        else:
            return json.JSONEncoder.default(self, obj)

# 主页面
def Parliament(request):
    return render(request,'Parliament.html')

# 获取单个 cons 的新版信息
def GetConsNewVersionInfo(request):
    try:
        data = request.POST
        consID = data['consID']
        
        cons = ConstitutionOffice.objects.filter(ID=consID).values()
        consinfo = list(cons)[0]
        version_list = json.loads( consinfo['constitution_version_list'] )
        if type(version_list) == int or len(version_list)==0:
            # 老版本迁移会出现空的情况，所以我们在这里直接制作第一版
            cons_name = consinfo['constitution_name']
            cons_describe = consinfo['constitution_describe']
            cons_term_describe = consinfo['constitution_term_describe']
            cons_status = consinfo['constitution_status']
            cons_name = consinfo['constitution_name']
            version_old_list = {}
            version_old_list.setdefault( str(1),{'name':cons_name,'status':cons_status,'level':1,'describe':cons_describe,'term':cons_term_describe} )
            version_info = version_old_list

            op_result = ConstitutionOffice.objects.filter(ID=consID).update(
                constitution_name = cons_name,\
                constitution_describe = cons_describe,\
                constitution_term_describe = cons_term_describe,\
                constitution_status = cons_status,\
                constitution_level = 'L3',\
                constitution_version = 1,\
                constitution_version_list = json.dumps(version_old_list),\
            )


        else:
            consversion = json.loads( consinfo['constitution_version_list'] ).keys()
            consversion = max(consversion, key=lambda x: int(x))
            version_info = version_list[consversion]
        consdata = {
            'cons_data': version_info
        }
        return HttpResponse(json.dumps(consdata,cls=ComplexEncoder))


    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# 获取单个 cons 信息
def GetConsInfo(request):
    try:
        data = request.POST
        consID = data['consID']
        
        cons = ConstitutionOffice.objects.filter(ID=consID).values()
        cons = list(cons)[0]

        consdata = {
            'cons_data': cons
        }
        return HttpResponse(json.dumps(consdata,cls=ComplexEncoder))


    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

def GetRongeindex(request):
    try:
        # 曲线数据
        updata = DailyPerformance_Basic.objects.values_list('up',flat=True)
        updata = list(updata)[1461:]
        dndata = DailyPerformance_Basic.objects.values_list('down',flat=True)
        dndata = list(dndata)[1461:]
        exdata = DailyPerformance_Basic.objects.values_list('expect',flat=True)
        exdata = list(exdata)[1461:]
        datelist = DailyPerformance_Basic.objects.values_list('dates',flat=True)
        datelist = list(datelist)[1461:]
        
        # 获取生命力
        vtdata = Vitality_Advance.objects.all().values()
        vtdata = list(vtdata)

        vtdata_now = vtdata[-1]
        vtdata_dict = {
            'Panlongindex_now': vtdata_now['Panlongindex'],
            'PowerMatrixindex_now': vtdata_now['PowerMatrixindex'],
            'MBMgrade_now': vtdata_now['MBMgrade'],
            'Except_now': vtdata_now['Except'],
            'AllValue_now': vtdata_now['AllValue'],
            'Vitality_now': vtdata_now['Vitality'],
        }

        vt_data = Vitality_Advance.objects.values_list('Vitality',flat=True)
        vt_data = list(vt_data)
        vt_datelist = Vitality_Advance.objects.values_list('dates',flat=True)
        vt_datelist = list(vt_datelist)


        # 健康状态
        # 获取 up down except vitality各自的3个比例，相加后 / 16
        now_up = updata[-1]
        max_up = max(updata)
        last7up_max = max(updata[-7:])
        last30up_max = max(updata[-30:])
        # (now / max + now / 7max + now / 30max) / 3
        up_health = ((now_up / max_up) + (now_up / last7up_max) + (now_up / last30up_max)) / 6

        now_down = dndata[-1]
        max_down = max(dndata)
        last7down_max = max(dndata[-7:])
        last30down_max = max(dndata[-30:])
        down_health = ((now_down / max_down) + (now_down / last7down_max) + (now_down / last30down_max) ) / 6

        now_except = exdata[-1]
        max_except = max(exdata)
        last7except_max = max(exdata[-7:])
        last30except_max = max(exdata[-30:])
        ex_health = ((now_except / max_except) + (now_except / last7except_max) + (now_except / last30except_max)) / 3

        #now_vitality = vtdata[-1]
        # max_vitality = max(vtdata)
        #max_vitality = 1600
        #last7vitality_max = max(vtdata[-7:])
        #last30vitality_max = max(vtdata[-30:])
        #vt_health = ((now_vitality / max_vitality) + (now_vitality / last7vitality_max) + (now_vitality / last30vitality_max)) / 3
        vt_health = 0

        healthindex = round( (up_health + down_health + ex_health + vt_health)/4 ,2)

        dl_data = {
            'date': datelist,
            'exdata': exdata,
            'vt_data': vt_data,
            'vt_datelist': vt_datelist,
            'vtdata_dict': vtdata_dict,
            'healthindex': healthindex,
        }
        return HttpResponse(json.dumps(dl_data,cls=ComplexEncoder))

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# 生命力方程
@csrf_exempt
def Vitality_addup(request):
    try:
        # panlong、pr、powermatrix、except、allvalue
        panlongindex = 100000
        panlong_mult = 1
        panlong_wg = 0.3

        powermatrix = 30000
        pm_mult = 1
        pm_wg = 0.2
        
        # get pr
        mbminfo = MBMCycleGrade.objects.all().values()
        mbminfo = list(mbminfo)[-1]
        push = mbminfo['push']
        squat = mbminfo['squat']
        pull = mbminfo['pull']
        mbmgrade = int(push) + int(squat) + int(pull)
        mbm_mult = 100
        mbm_wg = 0.25

        # get except
        exdata = DailyPerformance_Basic.objects.values_list('expect',flat=True)
        exdata = list(exdata)[1461:][-1]
        ex_mult = 100
        ex_wg = 0.05

        # get allvalue
        TCB = Transaction_CB.objects.all().values()
        TCB = list(TCB)
        complete_all = 0

        for s in TCB:
            # cb_all 只统计完成的和正在实施的任务，异常关闭的价值作废
            if s['trans_status'] == 'complete':
                complete_all += s['trans_amount']
        allvalue_mult = 0.1
        allvalue_wg = 0.2

        vt = panlongindex*panlong_mult*panlong_wg + powermatrix*pm_mult*pm_wg + mbmgrade*mbm_mult*mbm_wg + exdata*ex_mult*ex_wg + complete_all*allvalue_mult*allvalue_wg
        vt = int(vt)

        now = datetime.datetime.now()
        date_string = now.strftime("%Y-%m-%d")

        Vitality_Advance.objects.create(
            dates = date_string,
            Panlongindex = panlongindex,
            PowerMatrixindex = powermatrix,
            MBMgrade = mbmgrade,
            Except = exdata,
            AllValue = complete_all,
            Vitality = vt
        )
        
        return HttpResponse(200)

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

def KingHand(request):
    try:
        # 检查是否存在此高级协议，如果没有就创建
        data = request.POST
        Status = data['switchStatus']
        agreeinfo = AdvAgree.objects.filter(agree_name='KingHand').values()
        agreeinfo = list(agreeinfo)

        if agreeinfo:
            agreeid = agreeinfo[0]['ID']
            AdvAgree.objects.filter(ID=agreeid).update(agree_status=Status)
            return HttpResponse(200)
        
        else:
            # 找ID服务器获取ID---------------------------
            headers = {"content-type":"application/x-www-form-urlencoded"}
            url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
            req = requests.post(url,headers=headers)
            # 用这个方式获取内容
            req = json.loads(req.text)
            IDS = req['ID']
            create_time_stamp = req['create_time_stamp']
            # 把时间戳换成时间
            create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
            token_str = str(IDS) + str(create_time_stamp)
            agree_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
            # ------------------------------------------
            AdvAgree.objects.create(
                ID = IDS,\
                agree_name = 'KingHand',\
                agree_token = agree_token,\
                agree_status = Status,\
                create_time = create_time
            )
            return HttpResponse(200)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise


# 主页面关系图，获取cons下所有章程、里程点、任务，组成特殊数组
# def GetConsTree(request):
#     try:
#         alls = Proposals.objects.all().values()
#         alls = list(alls)[::-1]
        
#         for i in alls:
#             i['create_time'] = i['create_time'].strftime("%Y-%m-%d")
#             i['update_time'] = i['update_time'].strftime("%Y-%m-%d")

#         datalist = {
#         "total": len(alls),
#         "rows": alls
#         }

#         # 初始化
#         d3 = {"name":"LL","children":[]}
#         # 从cons 开始遍历
#         all_cons = ConstitutionOffice.objects.all().values()
#         all_cons = list(all_cons)
#         for i in all_cons:
#             # 判断是否存在
#             cons_ID = i['ID']
#             cons_name = i['constitution_name']
#             cons_list = {"name":cons_name,"value":cons_ID,"children":[]}
#             # 寻找cons下所有的 ms
#             cons_all_ms = ConstitutionMilestone.objects.filter(cons_ID=cons_ID).values()
#             cons_all_ms = list(cons_all_ms)
#             for ms in cons_all_ms:
#                 ms_ID = ms['ID']
#                 ms_name = ms['milestone_name']
#                 ms_list = {"name":ms_name,"value":ms_ID,"children":[]}
#                 # 寻找ms下所有的task
#                 ms_all_task = Taskmain.objects.filter(milestoneID=ms_ID).values()
#                 ms_all_task = list(ms_all_task)
#                 for task in ms_all_task:
#                     task_ID = task['ID']
#                     task_name = task['taskname']
#                     task_list = {"name":task_name,"value":task_ID}

#                     # mp_list添加到ms列表
#                     ms_list['children'].append(task_list)


#                 # 寻找ms下所有的mp
#                 ms_all_mp = Milepoint.objects.filter(milestoneID=ms_ID).values()
#                 ms_all_mp = list(ms_all_mp)
#                 for mp in ms_all_mp:
#                     mp_ID = mp['ID']
#                     mp_name = mp['milepoint_describe']
#                     mp_list = {"name":mp_name,"value":mp_ID}

#                     # mp_list添加到ms列表
#                     ms_list['children'].append(mp_list)

#                 # ms_list 添加到cons_list
#                 cons_list['children'].append(ms_list)

#             # cons_list添加到初始化列表
#             d3['children'].append(cons_list)
                    
#         return HttpResponse(json.dumps(d3,cls=ComplexEncoder))
#     except Exception as e:
#         print(e)
#         print('行号', e.__traceback__.tb_lineno)
#         raise

# 主页面卡片数据
def GetTopCard(request):
    allsectors = SectorAccount.objects.all().values()
    allsectors = len(allsectors)

    CONS = ConstitutionOffice.objects.filter(constitution_status='open').values()
    open_cons = len(CONS)
    CONSS = ConstitutionOffice.objects.all().values()
    all_cons = len(CONSS)
    cons_progress = round(open_cons / all_cons *100,2)
    cons_progress = str(cons_progress) + '%'

    PROP = Proposals.objects.filter(proposal_status='open').values()
    open_prop = len(PROP)
    PROPA = Proposals.objects.all().values()
    all_prop = len(PROPA)
    prop_progress = round(open_prop / all_prop *100,2)
    prop_progress = str(prop_progress) + '%'

    
    exp = DailyPerformance_Basic.objects.all().values()
    exp = list(exp)[-1]['expect']

    data = {
        "dpm_num": allsectors,\
        "open_cons": open_cons,\
        "all_cons": all_cons,\
        "cons_progress": cons_progress,\
        "open_prop": open_prop,\
        "all_prop": all_prop,\
        "prop_progress": prop_progress,\
        "now_exp": exp,\
    }
    
    return HttpResponse(json.dumps(data,cls=ComplexEncoder))


# 获取cons列表
def GetConsList(request):
    if request.is_ajax():
        CONS = ConstitutionValue_PM.objects.filter(Q(constitution_status='open')|Q(constitution_status='in decision')).values()
        CONS = list(CONS)
        CONS = sorted(CONS, key=lambda k: k['constitution_fullvalue'], reverse=True)

        CONS_list = {
            'CONS': CONS
        }
        return HttpResponse(json.dumps(CONS_list,cls=ComplexEncoder))

# 从office获取cons列表
def GetConsList_office(request):
    if request.is_ajax():
        CONS = ConstitutionOffice.objects.filter(Q(constitution_status='open')|Q(constitution_status='in decision')).values()
        CONS = list(CONS)

        CONS_list = {
            'CONS': CONS
        }
        return HttpResponse(json.dumps(CONS_list,cls=ComplexEncoder))

# 提案全数据 bt
def TableProposal(request):
    try:
        alls = Proposals.objects.all().values()
        alls = list(alls)[::-1]

        opens = Proposals.objects.filter(Q(proposal_status='open') | Q(proposal_status='mediate') | Q(proposal_status='in decision')).values()
        
        for i in alls:
            i['create_time'] = i['create_time'].strftime("%Y-%m-%d")
            i['update_time'] = i['update_time'].strftime("%Y-%m-%d")

        datalist = {
            "total": len(alls),
            "opens": len(opens),
            "rows": alls
        }
        
        return HttpResponse(json.dumps(datalist,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# 章程全数据 bt
def TableConstitution(request):
    
    alls = ConstitutionValue_PM.objects.filter(constitution_status='open').values()
    alls = list(alls)
    for i in alls:
        conID = i['ID']
        consinfo = ConstitutionOffice.objects.filter(ID=conID).values()
        consinfo = list(consinfo)[0]
        constype = consinfo['constitution_level']

        i.setdefault('constitution_level',constype)
        i['create_time'] = i['create_time'].strftime("%Y-%m-%d")
        i['update_time'] = i['update_time'].strftime("%Y-%m-%d")


    alls = sorted(alls, key=lambda k: k['constitution_fullvalue'], reverse=True)

    datalist = {
    "total": len(alls),
    "rows": alls
    }
    return HttpResponse(json.dumps(datalist,cls=ComplexEncoder))

# 只获取cons 下的mails，用于下拉菜单选项
def GetMilestone_forcons(request):
    try:
        data = request.POST
        consID = data['consID']
        
        ms = ConstitutionMilestone.objects.filter(cons_ID=consID).values()
        ms = list(ms)

        ms_data = {
            'ms_data': ms
        }
        return HttpResponse(json.dumps(ms_data,cls=ComplexEncoder))


    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# 获取全部章程的全部数据作为时间线
def GetAllTimeline(request):
    try:

        timelines = []
        considlist = []

        # 全部章程时间
        consinfo = ConstitutionOffice.objects.filter().values()
        consinfo = list(consinfo)

        for c in consinfo:
            status = c['constitution_status']
            constitution_name = c['constitution_name']
            consid = c['ID']
            cons_createtime = c['create_time'].strftime("%Y-%m-%d")
            cons_name = '[' + constitution_name + '] 章程启动'
            # 如果是oepn，只记录开始时间，如果是close，两个时间都记录
            if status == 'close':
                cons_closetime = c['update_time'].strftime("%Y-%m-%d")
                cons_c_name = '[' + constitution_name + '] 章程关闭'
                timelines.append( {"consid": consid, "date": cons_closetime, "event": cons_c_name} )
            cons_c_name = '[' + constitution_name + '] 章程关闭'
            timelines.append( {"consid": consid, "date": cons_createtime, "event": cons_name} )
            considlist.append( [consid,constitution_name] )
        # 获取里程碑记录
        ms = ConstitutionMilestone.objects.filter(milestone_status='close').values()
        ms = list(ms)
        for i in ms:
            consid = i['cons_ID']
            ms_createtime = i['update_time'].strftime("%Y-%m-%d")
            # 拼接名字
            milestone_name = '完成里程碑 [' + i['milestone_name'] + ']'
            timelines.append( {"consid": consid, "date": ms_createtime, "event": milestone_name} )


        # 里程点
        mp = Milepoint.objects.filter(milepoint_status=True).values()
        mp = list(mp)
        for p in mp:
            # 查询所在的里程碑所在的cons
            msid = p['milestoneID']
            msinfo = list( ConstitutionMilestone.objects.filter(ID=msid).values() )[0]
            consid = msinfo['cons_ID']

            mp_createtime = p['update_time'].strftime("%Y-%m-%d")
            milepoint_describe = p['milepoint_describe']
            milestone_Number = p['milestone_Number']
            milestoneName = p['milestoneName']

            # 拼接名字
            milepoint_name = '完成里程碑 [' + milestoneName + '] 第' + str(milestone_Number) + '阶段 [' + milepoint_describe + ']'
            timelines.append( {"consid": consid, "date": mp_createtime, "event": milepoint_name} )
            

        # 获取提案记录
        prop = Proposals.objects.all().values()
        prop = list(prop)
        for s in prop:
            prop_id = s['ID']
            consid = s['constitution_ID']
            prop_createtime = s['update_time'].strftime("%Y-%m-%d")
            proposal_name = s['proposal_name']
            proposal_status = s['proposal_status']
            constitution_name = s['constitution_name']

            if proposal_status == 'deny':
                prop_name = '[' + constitution_name + '] 章程拒绝 【核心提案GOV-'+str(prop_id)+'】'+proposal_name
                timelines.append( {"consid": consid, "date": prop_createtime, "event": prop_name} )
                

            elif proposal_status == 'passed':
                prop_name = '[' + constitution_name + '] 章程通过 【核心提案GOV-'+str(prop_id)+'】'+proposal_name
                timelines.append( {"consid": consid, "date": prop_createtime, "event": prop_name} )
        
        timelines = sorted(timelines, key=lambda x: x["date"])
        data = {
            'idlist': considlist,
            'data': timelines
        }

        return HttpResponse(json.dumps(data,cls=ComplexEncoder))


    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# 获取cons 下的所有里程碑完成记录与提案通过的记录，作为时间线数据
# 记录的格式：{"date": "1月23日", "event": "项目启动"},
def GetConsTimeline(request):
    try:
        data = request.POST
        consID = data['consID']
        # 获取cons 创建时间
        consinfo = ConstitutionOffice.objects.filter(ID=consID).values()
        consinfo = list(consinfo)[0]

        createtime = consinfo['create_time'].strftime("%Y-%m-%d")
        # 初始化
        timelines = [
            {"date": createtime, "event": "项目启动"},
        ]

        # 获取里程碑记录
        ms = ConstitutionMilestone.objects.filter(cons_ID=consID, milestone_status='close').values()
        ms = list(ms)
        for i in ms:
            ms_createtime = i['update_time'].strftime("%Y-%m-%d")
            # 拼接名字
            milestone_name = '完成里程碑 [' + i['milestone_name'] + ']'
            timelines.append( {"date": ms_createtime, "event": milestone_name} )


        # 里程点
        mp = Milepoint.objects.filter(cons_ID=consID, milepoint_status=True).values()
        mp = list(mp)
        for p in mp:
            mp_createtime = p['update_time'].strftime("%Y-%m-%d")
            milepoint_describe = p['milepoint_describe']
            milestone_Number = p['milestone_Number']
            milestoneName = p['milestoneName']

            # 拼接名字
            milepoint_name = '完成里程碑 [' + milestoneName + '] 第' + str(milestone_Number) + '阶段 [' + milepoint_describe + ']'
            timelines.append( {"date": mp_createtime, "event": milepoint_name} )
            

        # 获取提案记录
        prop = Proposals.objects.filter(constitution_ID=consID).values()
        prop = list(prop)
        for s in prop:
            prop_id = s['ID']
            prop_createtime = s['update_time'].strftime("%Y-%m-%d")
            proposal_name = s['proposal_name']
            proposal_status = s['proposal_status']

            if proposal_status == 'deny':
                prop_name = '拒绝 【核心提案GOV-'+str(prop_id)+'】'+proposal_name
                timelines.append( {"date": prop_createtime, "event": prop_name} )
                timelines = sorted(timelines, key=lambda x: x["date"])

            elif proposal_status == 'passed':
                prop_name = '通过 【核心提案GOV-'+str(prop_id)+'】'+proposal_name
                timelines.append( {"date": prop_createtime, "event": prop_name} )
                timelines = sorted(timelines, key=lambda x: x["date"])

        data = {
            'data': timelines
        }

        return HttpResponse(json.dumps(data,cls=ComplexEncoder))


    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise


# 获取cons 下的 mails
def GetMilestone(request):
    try:
        data = request.POST
        consID = data['consID']
        ms_list = []
        ms = ConstitutionMilestone.objects.filter(cons_ID=consID,milestone_status='open').values()
        ms = list(ms)
        for i in ms: 
            msID = i['ID']
            # -----------
            # 任务
            # ms_task = Taskmain.objects.filter(milestoneID=msID).values()
            # # 里程点
            mp = Milepoint.objects.filter(milestoneID=msID).values()
            mp_done = Milepoint.objects.filter(milestoneID=msID,milepoint_status=True).values()
            # num 是计算所有的阶段加起来的完成度
            # 因为 目前还没有做里程碑阶段，所以都是 50%
            if len(mp) == 0:
                num = 0
            else:
                num = round(len(mp_done) / len(mp) , 1)
            # -----------

            # 实际返回给前端的是里程碑 3 元组
            ms_data = [msID,i['milestone_name'],num]
            ms_list.append(ms_data)
        
        ms_data = {
            'ms_data': ms_list
        }
        return HttpResponse(json.dumps(ms_data,cls=ComplexEncoder))


    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# 获取 agree 列表
def GetAgreeList(request):
    try:
        # 初始化协议
        # 在章程首次升级为 L 系列或 side，会创建一个同名协议，将章程描述作为协议内容
        # 这里的话，可以通过识别来识别序号，将序号内容作为一条一条的协议记录
        pa = PaxosAgree.objects.all().values()
        pa = list(pa)
        painfo = {
            'data': pa,
        }
        return HttpResponse(json.dumps(painfo,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# 获取领导协议列表
def GetLeaderAgreeList(request):
    try:
        leda = LeaderAgree.objects.all().values()
        leda = list(leda)

        cur_leda = LeaderAgree.objects.filter(leaderagree_status='leader').values()
        cur_leda = list(cur_leda)
        if cur_leda:
            cur_leda_name = cur_leda[0]['leaderagree_name']
        else:
            cur_leda_name = '无'

        all = {
            'data': leda,
            'cur_leda_name': cur_leda_name
        }
        return HttpResponse(json.dumps(all,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# 获取领导协议列表
def GetAdvAgreeList(request):
    try:
        adva = AdvAgree.objects.all().values()
        adva = list(adva)

        all = {
            'data': adva,
        }
        return HttpResponse(json.dumps(all,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

def CreateLeaderAgree(request):
    try:
        data = request.POST
        leadname = data['leadname']
        agree_describe = data['agree_describe']

        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS = req['ID']
        create_time_stamp = req['create_time_stamp']
        # 把时间戳换成时间
        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
        token_str = str(IDS) + str(create_time_stamp)
        agree_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
        # ------------------------------------------
        LeaderAgree.objects.create(
            ID = IDS,\
            leaderagree_name = leadname,\
            leaderagree_content = agree_describe,\
            leaderagree_token = agree_token,\
            leaderagree_status = 'open',\
            create_time = create_time
        )

        return HttpResponse(200)


    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

def CreateAdvanceAgree(request):
    try:
        data = request.POST
        advagreename = data['advagreename']
        agree_describe = data['agree_describe']

        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS = req['ID']
        create_time_stamp = req['create_time_stamp']
        # 把时间戳换成时间
        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
        token_str = str(IDS) + str(create_time_stamp)
        agree_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
        # ------------------------------------------
        AdvAgree.objects.create(
            ID = IDS,\
            agree_name = advagreename,\
            agree_content = agree_describe,\
            agree_token = agree_token,\
            agree_status = 'pending',\
            agree_register_status = 'no register',\
            create_time = create_time
        )

        return HttpResponse(200)


    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

def RegisterAdvAgree(request):
    try:
        data = request.POST
        advID = data['advID']
        switchStatus = data['switchStatus']

        if switchStatus:
            # 检查注册条件
            aainfo = AdvAgree.objects.filter(ID=advID).values()
            aaname = list(aainfo)[0]['agree_name']
            advagree = globals().get(aaname)
            if callable(advagree):
                AdvAgree.objects.filter(ID=advID).update(
                    agree_register_status = 'register'
                )
                info = {
                    'rg_status': 'register'
                }
                return HttpResponse(json.dumps(info,cls=ComplexEncoder))
            else:
                # 没有此函数，无法注册
                info = {
                    'rg_status': 'unable',
                    'rg_name': aaname
                }
                return HttpResponse(json.dumps(info,cls=ComplexEncoder))


        else:
            AdvAgree.objects.filter(ID=advID).update(
                agree_register_status = 'no register'
            )
            info = {
                'rg_status': 'no register'
            }
            return HttpResponse(json.dumps(info,cls=ComplexEncoder))
            


    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise


def ChangeLeaderAgree(request):
    data = request.POST
    leaderagreeID = data['leaderagreeID']

    LeaderAgree.objects.all().update(leaderagree_status='open')
    LeaderAgree.objects.filter(ID=leaderagreeID).update(leaderagree_status='leader')

    return HttpResponse(200)

# 获取领导和高级协议
def GetAdvanceAgree(request):
    cur_leda = LeaderAgree.objects.filter(leaderagree_status='leader').values()
    cur_leda = list(cur_leda)
    if cur_leda:
        cur_leda_name = cur_leda[0]['leaderagree_name']
        leaderagree_content = cur_leda[0]['leaderagree_content']
    else:
        cur_leda_name = '无'
        leaderagree_content = '无'

    advinfo = AdvAgree.objects.filter(agree_register_status='register').filter(agree_status='trigger').values()
    advinfo = list(advinfo)

    all = {
        'cur_leda_name': cur_leda_name,
        'leaderagree_content': leaderagree_content,
        'advinfo': advinfo
    }

    return HttpResponse(json.dumps(all,cls=ComplexEncoder))

def GetLeaderAgree_forID(request):
    data = request.POST
    laID = data['laID']
    ledainfo = LeaderAgree.objects.filter(ID=laID).values()
    ledainfo = list(ledainfo)[0]
    all = {
        'ledainfo': ledainfo
    }

    return HttpResponse(json.dumps(all,cls=ComplexEncoder))

def GetAdvanceAgree_forID(request):
    data = request.POST
    advID = data['advID']
    advinfo = AdvAgree.objects.filter(ID=advID).values()
    advinfo = list(advinfo)[0]
    all = {
        'advinfo': advinfo
    }

    return HttpResponse(json.dumps(all,cls=ComplexEncoder))

def EditLeaderAgree(request):
    try:
        data = request.POST
        laID = data['laID']
        leaderagree_name = data['leaderagree_name']
        leaderagree_content = data['leaderagree_content']

        LeaderAgree.objects.filter(ID=laID).update(
            leaderagree_name = leaderagree_name,\
            leaderagree_content = leaderagree_content
        )

        return HttpResponse(200)


    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

def EditAdvanceAgree(request):
    try:
        data = request.POST
        advID = data['advID']
        advagreename_edit = data['advagreename_edit']
        advagree_content = data['advagree_content']
        AdvAgree.objects.filter(ID=advID).update(
            agree_name = advagreename_edit,\
            agree_content = advagree_content
        )

        return HttpResponse(200)


    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise


# 只获取里程碑信息
def GetMilestonebaseinfo(request):
    try:
        data = request.POST
        mileID = data['milesID']
        ms = ConstitutionMilestone.objects.filter(ID=mileID,milestone_status='open').values()
        ms = list(ms)[0]
        msinfo = {
            'ms': ms,
        }
        return HttpResponse(json.dumps(msinfo,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

def GetMilestoneinfo(request):
    try:
        data = request.POST
        mileID = data['milesID']
        
        ms = ConstitutionMilestone.objects.filter(ID=mileID).values()
        ms = list(ms)[0]

        # 获取任务数
        ms_task = Taskmain.objects.filter(milestoneID=mileID).values()
        ms_task_close = Taskmain.objects.filter(milestoneID=mileID).filter(Q(task_status='success') | Q(task_status='discord')).values()
        ms_task_num = len(ms_task)
        ms_task_close_num = len(ms_task_close)


        # 获取里程点,mp的列表通过order_by排序
        mp = Milepoint.objects.filter(milestoneID=mileID).order_by('milestone_Number').values()
        mp_close = Milepoint.objects.filter(milestoneID=mileID).filter(milepoint_status=True).values()
        mp_num = len(mp)
        mp_close_num = len(mp_close)
        mp_list = list(mp)

        msinfo = {
            'ms': ms,
            'mp_list': mp_list,
            'mp_data': [mp_close_num,mp_num],
            'mst_data': [ms_task_close_num,ms_task_num]
        }
        return HttpResponse(json.dumps(msinfo,cls=ComplexEncoder))

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# 创建mails里程碑
def CreateMilestone(request):
    try:
        data = request.POST
        consID = data['consID']
        milesname = data['milesName']
        milesdes = data['milesDesr']
        stars = data['mp_stars']
        milesdes = json.dumps(milesdes)

        milepoints = json.loads( data['milesPointlist'] )

        milestone_status = 'open'
        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS = req['ID']
        create_time_stamp = req['create_time_stamp']
        # 把时间戳换成时间
        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
        token_str = str(IDS) + str(create_time_stamp)
        milestone_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
        # ------------------------------------------
        ConstitutionMilestone.objects.create(
            ID = IDS,\
            cons_ID = consID,\
            milestone_name = milesname,\
            milestone_describe = milesdes,\
            milestone_token = milestone_token,\
            milestone_status = milestone_status,\
            milestone_ex = stars,\
            create_time = create_time
        )
         # 查询部门
        dpminfo = ConstitutionOffice.objects.filter(ID=consID).values()
        dpmID = list(dpminfo)[0]['duty_dpm_ID']

        # 生成里程阶段
        milestone_Number = 1
        for i in milepoints:
            pointName = i['name']
            offeringID = i['offeringID']
            offering = i['offering']
            # 找ID服务器获取ID---------------------------
            headers = {"content-type":"application/x-www-form-urlencoded"}
            url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
            req = requests.post(url,headers=headers)
            # 用这个方式获取内容
            req = json.loads(req.text)
            IDP = req['ID']
            create_time_stamp = req['create_time_stamp']
            # 把时间戳换成时间
            create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
            token_str = str(IDS) + str(create_time_stamp)
            milepoint_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
            # ------------------------------------------
            Milepoint.objects.create(
                ID = IDP,\
                milestoneID = IDS,\
                cons_ID = consID,\
                milestoneName = milesname,\
                milepoint_describe = pointName,\
                milestone_Number = milestone_Number,\
                OfferingID = offeringID,\
                OfferingName = offering,\
                milepoint_token = milepoint_token,\
                milepoint_status = False,\
                create_time = create_time
            )

            milestone_Number += 1

        # 创建订单状态
        trans_info = {
            'trans_type' : 'ms_create',
            'msID' : IDS,
            'mpID' : 0,
            'duty_dpm_ID' : dpmID,
            'ms_type' : 'ms',
            'milepoint_ex_num' : stars
        }
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/CreativeBroker/Transaction_Center/'
        req = requests.post(url,json=trans_info,headers=headers)
        return HttpResponse(200)

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise
# 编辑里程碑
def EditMilestoneinfo(request):
    try:
        data = request.POST
        milesID = data['milesID']
        milesname = data['milesName']
        milesdes = data['milesDesr']
        milestars = data['milestars']
        milesdes = json.dumps(milesdes)

        consinfo = ConstitutionMilestone.objects.filter(ID=milesID).values()
        consID = list(consinfo)[0]['cons_ID']
        dpminfo = ConstitutionOffice.objects.filter(ID=consID).values()
        dpmID = list(dpminfo)[0]['duty_dpm_ID']

        # 先创建订单
        trans_info = {
            'trans_type' : 'ms_create',
            'msID' : milesID,
            'mpID' : 0,
            'duty_dpm_ID' : dpmID,
            'ms_type' : 'ms',
            'milepoint_ex_num' : milestars
        }
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/CreativeBroker/Transaction_Center/'
        req = requests.post(url,json=trans_info,headers=headers)
        # 再改成修改订单
        ConstitutionMilestone.objects.filter(ID=milesID).update(milestone_name=milesname,milestone_describe=milesdes,milestone_ex=milestars)
        return HttpResponse(200)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise
# 完成里程碑
def MilestoneOver(request):
    try:
        data = request.POST
        milesID = data['milesID']
        now_time = timezone.now()

        # 创建订单状态
        trans_info = {
            'trans_type' : 'ms_complete',
            'msID' : milesID,
            'ms_type' : 'ms_add',
        }
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/CreativeBroker/Transaction_Center/'
        req = requests.post(url,json=trans_info,headers=headers)
        ConstitutionMilestone.objects.filter(ID=milesID).update(milestone_status='close',dead_time=now_time)
        
        # 结算券
        
        return HttpResponse(200)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# 获取里程点
def GetMilepoint(request):
    try:
        data = request.POST
        milesID = data['milesID']
        mpinfo = Milepoint.objects.filter(milestoneID=milesID).values()
        mpinfo = list(mpinfo)[::-1]
        mpdata = {
            'mpinfo':mpinfo
        }
        return HttpResponse(json.dumps(mpdata,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# 创建里程点
# def CreateMilepoint(request):
#     try:
#         data = request.POST
#         consID = data['constitution_id']
#         milesID = data['milesID']
#         milepoint_describe = data['milepoint_describe']
#         comply_num= int(data['comply_num'])
#         milepointOptions = data['milepointOptions']
#         ex_milepoint = data['ex_milepoint']
#         # 找ID服务器获取ID---------------------------
#         headers = {"content-type":"application/x-www-form-urlencoded"}
#         url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
#         req = requests.post(url,headers=headers)
#         # 用这个方式获取内容
#         req = json.loads(req.text)
#         IDS = req['ID']
#         create_time_stamp = req['create_time_stamp']
#         # 把时间戳换成时间
#         create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
#         token_str = str(IDS) + str(create_time_stamp)
#         milepoint_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
#         # 如果是目标，此刻就是0，如果是限制，就是填写的数字
#         if milepointOptions == 'object':
#             readynum = 0
#             ms_type = 'ms_add'
#         elif milepointOptions == 'violate':
#             readynum = comply_num
#             ms_type = 'ms_reduce'
#         # ------------------------------------------
#         Milepoint.objects.create(
#             ID = IDS,\
#             cons_ID = consID,\
#             milestoneID = milesID,\
#             milepoint_describe = milepoint_describe,\
#             milepoint_type = milepointOptions,\
#             milepoint_num = comply_num,\
#             milepoint_readynum = readynum,\
#             milepoint_ex = ex_milepoint,\
#             milepoint_token = milepoint_token,\
#             milepoint_record = '',\
#             milepoint_status = 'open',\
#             create_time = create_time
#         )

#         # 查询部门
#         dpminfo = ConstitutionOffice.objects.filter(ID=consID).values()
#         dpmID = list(dpminfo)[0]['duty_dpm_ID']

#         # 创建订单状态
#         trans_info = {
#             'trans_type' : 'mp_create',
#             'msID' : milesID,
#             'mpID' : IDS,
#             'duty_dpm_ID' : dpmID,
#             'ms_type' : ms_type,
#             'milepoint_ex_num' : ex_milepoint
#         }
#         headers = {"content-type":"application/x-www-form-urlencoded"}
#         url = 'http://127.0.0.1:8111/CreativeBroker/Transaction_Center/'
#         req = requests.post(url,json=trans_info,headers=headers)
#         return HttpResponse(200)
#     except Exception as e:
#         print(e)
#         print('行号', e.__traceback__.tb_lineno)
#         raise
def CreateMilepoint(request):
    try:
        data = request.POST
        milestone_ID = data['milestone_ID']
        inputValue = data['inputValue']

        # 获取此里程碑的章程号
        milepoint_list = ConstitutionMilestone.objects.filter(ID=milestone_ID).values()
        consid = list(milepoint_list)[0]['cons_ID']
        milestoneName = list(milepoint_list)[0]['milestone_name']
        # 获取里程碑最后一个编号
        max_milestone_number = Milepoint.objects.filter(milestoneID=milestone_ID).aggregate(models.Max('milestone_Number'))['milestone_Number__max']
        if max_milestone_number is not None:
            # 执行您的逻辑，使用 max_milestone_number
            milestone_Number = max_milestone_number +1
        else:
            # 处理空的情况
            milestone_Number = 1

        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS = req['ID']
        create_time_stamp = req['create_time_stamp']
        # 把时间戳换成时间
        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
        token_str = str(IDS) + str(create_time_stamp)
        milepoint_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()

        # ------------------------------------------
        Milepoint.objects.create(
            ID = IDS,\
            milestoneID = milestone_ID,\
            cons_ID = consid,\
            milestoneName = milestoneName,\
            milepoint_describe = inputValue,\
            milestone_Number = milestone_Number,\
            milepoint_token = milepoint_token,\
            milepoint_status = False,\
            create_time = create_time
        )

        data = {
            'mpid': IDS,
            'mpname': inputValue,
            'milestone_Number': milestone_Number
        }

        print(data)

        return HttpResponse(json.dumps(data))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# 删除里程点
def DeleteMilepoint(request):
    try:
        data = request.POST
        mpid = data['mpid']

        Milepoint.objects.filter(ID=mpid).delete()

        return HttpResponse(200)

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# 选择奖励
def ChooseOffering(request):
    try:
        data = request.POST
        mpid = data['mpid']
        offering = data['offering']
        offeringID = data['offeringID']

        Milepoint.objects.filter(ID=mpid).update(
            OfferingID = offeringID,\
            OfferingName = offering
        )

        return HttpResponse(200)

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise



# 完成里程点
def ChangeMilepointStatus(request):
    try:
        data = request.POST
        mpid = data['mpid']

        # 检查点击后的状态，如果是true，那么判断前面所有的里程碑是否完成，否则返回提示存在依赖阶段未完成
        # 获取 milestone 下的所有阶段
        milep_info = Milepoint.objects.filter(ID=mpid).values()
        milep_info = list(milep_info)[0]
        msid = milep_info['milestoneID']
        mp_number = milep_info['milestone_Number']
        miles_info = Milepoint.objects.filter(milestoneID=msid).values()
        smaller_milepoints = miles_info.filter(milestone_Number__lt=mp_number)
        
        if smaller_milepoints.exists():
            if smaller_milepoints.filter(milepoint_status=False).exists():
                # 有阶段不为 true的，直接返回给前端让他弹窗
                # pass：允许完成，deny：拒绝完成，change：撤回完成
                result = {
                    'status' : 'deny'
                }
                return HttpResponse(json.dumps(result))
            
            else:
                # 记录并返回
                Milepoint.objects.filter(ID=mpid).update(
                    milepoint_status = True
                )
                # 兑现券
                offeringID = milep_info['OfferingID']
                offinfo = FoundationOffering.objects.filter(ID=offeringID).values()
                offinfo = list(offinfo)[0]
                offName = offinfo['Offering_Name']
                OffValue = offinfo['Offering_Value']
                ofFoundation = offinfo['ofFoundation']
                Offering_Status = offinfo['Offering_Status']
                
                Offering_Allocation = offinfo['Offering_Allocation']

                # 找ID服务器获取ID---------------------------
                headers = {"content-type":"application/x-www-form-urlencoded"}
                url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
                req = requests.post(url,headers=headers)
                # 用这个方式获取内容
                req = json.loads(req.text)
                IDS = req['ID']
                create_time_stamp = req['create_time_stamp']
                # 把时间戳换成时间
                create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
                token_str = str(IDS) + str(create_time_stamp)
                tk_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
                # ------------------------------------------

                UserHaveTicket.objects.create(
                    TicketID = IDS,\
                    Ticket_Token = tk_token,\
                    OfferingID = offeringID,\
                    Offering_Name = offName,\
                    Offering_Value = OffValue,\
                    ofFoundation = ofFoundation,\
                    Offering_Status = Offering_Status,\
                    Have_Status = 'open',\
                    create_time = create_time,\
                )

                Offering_Allocation += 1
                FoundationOffering.objects.filter(ID=offeringID).update(Offering_Allocation=Offering_Allocation)

                
                result = {
                    'status' : 'pass'
                }
                return HttpResponse(json.dumps(result))
                
        else:
            
            # 这个分支表示是第一个里程点，没有在他前面的了，所以可以返回pass
            Milepoint.objects.filter(ID=mpid).update(
                milepoint_status = True
            )
            # 兑现券
            offeringID = milep_info['OfferingID']
            offinfo = FoundationOffering.objects.filter(ID=offeringID).values()
            offinfo = list(offinfo)[0]
            offName = offinfo['Offering_Name']
            OffValue = offinfo['Offering_Value']
            ofFoundation = offinfo['ofFoundation']
            Offering_Status = offinfo['Offering_Status']

            Offering_Allocation = offinfo['Offering_Allocation']
            
            # 找ID服务器获取ID---------------------------
            headers = {"content-type":"application/x-www-form-urlencoded"}
            url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
            req = requests.post(url,headers=headers)
            # 用这个方式获取内容
            req = json.loads(req.text)
            IDS = req['ID']
            create_time_stamp = req['create_time_stamp']
            # 把时间戳换成时间
            create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
            token_str = str(IDS) + str(create_time_stamp)
            tk_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
            # ------------------------------------------
            UserHaveTicket.objects.create(
                TicketID = IDS,\
                Ticket_Token = tk_token,\
                OfferingID = offeringID,\
                Offering_Name = offName,\
                Offering_Value = OffValue,\
                ofFoundation = ofFoundation,\
                Offering_Status = Offering_Status,\
                Have_Status = 'open',\
                create_time = create_time,\
            )
            Offering_Allocation += 1
            FoundationOffering.objects.filter(ID=offeringID).update(Offering_Allocation=Offering_Allocation)

            result = {
                'status' : 'pass'
            }
            return HttpResponse(json.dumps(result))

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# 获取里程点数字
def GetMilepointRecordNum(request):
    try:
        data = request.POST
        mpID = data['mpID']
        mpinfo = Milepoint.objects.filter(ID=mpID).values()
        mpinfo = list(mpinfo)[0]
        mp_readynum = mpinfo['milepoint_readynum']
        mp_num = mpinfo['milepoint_num']
        mp_type = mpinfo['milepoint_type']

        mpdata = {
            'mp_readynum': mp_readynum,
            'mp_num': mp_num,
            'mp_type': mp_type
        }
        return HttpResponse(json.dumps(mpdata))

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# 添加里程点记录
def AddMilepointRecord(request):
    try:
        data = request.POST
        mpID = data['mpID']
        milepoint_record = data['milepoint_record']

        mpinfo = Milepoint.objects.filter(ID=mpID).values()
        mpinfo = list(mpinfo)[0]
        mp_type = mpinfo['milepoint_type']
        mp_readynum = mpinfo['milepoint_readynum']
        max_num =  mpinfo['milepoint_num']
        mp_record = mpinfo['milepoint_record']

        if mp_type == 'object':
            readynum = mp_readynum + 1
            # 判断是否达到目标,触发动作
            if max_num == readynum:
                # 创建订单状态
                trans_info = {
                    'trans_type' : 'mp_object_complete',
                    'mpID' : mpID,
                }
                headers = {"content-type":"application/x-www-form-urlencoded"}
                url = 'http://127.0.0.1:8111/CreativeBroker/Transaction_Center/'
                req = requests.post(url,json=trans_info,headers=headers)
                # 判断状态
                req = json.loads(req.text)
                if req == 200:
                    Milepoint.objects.filter(ID=mpID).update(milepoint_status='complete')

        elif mp_type == 'violate':
            readynum = mp_readynum - 1
            # 判断是次数为0了
            if readynum == 0:
                # 创建订单状态
                trans_info = {
                    'trans_type' : 'mp_violate_fail',
                    'mpID' : mpID,
                }
                headers = {"content-type":"application/x-www-form-urlencoded"}
                url = 'http://127.0.0.1:8111/CreativeBroker/Transaction_Center/'
                req = requests.post(url,json=trans_info,headers=headers)
                req = json.loads(req.text)
                if req == 200:
                    Milepoint.objects.filter(ID=mpID).update(milepoint_status='fail')
        
        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS = req['ID']
        create_time_stamp = req['create_time_stamp']
        # 把时间戳换成时间
        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
        token_str = str(IDS) + str(create_time_stamp)
        mp_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
        # ------------------------------------------

        # 为空表示首次添加记录
        if mp_record:
            mp_record = json.loads( mp_record )
            mp_record.setdefault(IDS,milepoint_record)
        else:
            mp_record = {IDS:milepoint_record}
        mp_record = json.dumps(mp_record)

        Milepoint.objects.filter(ID=mpID).update(milepoint_readynum=readynum,milepoint_record=mp_record)
        return HttpResponse(readynum)
    
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise

# # cons下 合约数据 
# def TableAgreement_for_cons(request):
#     if request.is_ajax():
#         try:
#             data = request.POST
#             consID = data['consID']
#             agrees = AJAgreement.objects.filter(constitution_ID=consID).values()
#             agrees = list(agrees)

#             for i in agrees:
#                 agreeID = i['ID']
#                 # 查询执行次数
#                 agree_ex_num_comply = len( Ex_Adjudication.objects.filter(agreeID=agreeID,addagreeOptions='comply'))
#                 agree_ex_num_violate = len( Ex_Adjudication.objects.filter(agreeID=agreeID,addagreeOptions='violate'))
#                 i['create_time'] = i['create_time'].strftime("%Y-%m-%d")
#                 i['update_time'] = i['update_time'].strftime("%Y-%m-%d")
#                 # 更新到本次的字典返回给前端
#                 i.update({'comply':agree_ex_num_comply})
#                 i.update({'violate':agree_ex_num_violate})

#             aggrlist = {
#                 "agrees": agrees 
#             }
#             return HttpResponse(json.dumps(aggrlist))
#         except Exception as e:
#             print(e)

# cons下 提案数据
def TableProposal_for_cons(request):
    if request.is_ajax():
        data = request.POST
        consID = data['consID']
        prop = Proposals.objects.filter(constitution_ID=consID).values()
        prop = list(prop)[::-1]
    
    for i in prop:
        i['create_time'] = i['create_time'].strftime("%Y-%m-%d")
        i['update_time'] = i['update_time'].strftime("%Y-%m-%d")

    datalist = {
        "total": len(prop),
        "rows": prop
    }
    return HttpResponse(json.dumps(datalist,cls=ComplexEncoder))

# 所有开放 proposal
def TableProposal_open(request):
    if request.is_ajax():
        prop = Proposals.objects.filter(Q(proposal_status='open') | Q(proposal_status='mediate') | Q(proposal_status='in decision')).values()
        prop = list(prop)[::-1]

    for i in prop:
        i['create_time'] = i['create_time'].strftime("%Y-%m-%d")
        i['update_time'] = i['update_time'].strftime("%Y-%m-%d")

    datalist = {
        "total": len(prop),
        "rows": prop
    }
    return HttpResponse(json.dumps(datalist,cls=ComplexEncoder))

# 获取单个提案内容
def TableProposal_single(request):
    try:
        data = request.POST
        propID = data['propID']
        prop = Proposals.objects.filter(ID=propID).values()
        prop = list(prop)[0]

        datalist = {
            "rows": prop
        }
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        raise
    return HttpResponse(json.dumps(datalist,cls=ComplexEncoder))

# 日常数据 bt
def TablePerformance(request):
    alls = DailyPerformance_Basic.objects.all().values()
    alls = list(alls)[::-1]
    try:
        for i in alls:
            i['dates'] = i['dates'].strftime("%Y-%m-%d")
    except:
        pass
    datalist = {
        "total": len(alls),
        "rows": alls
    }
    return HttpResponse(json.dumps(datalist,cls=ComplexEncoder))

# 创建决策节点信息（隐藏，并且没用）
def createnodeinfo(request):
    try:
        data = request.POST
        NodeName = data['node_name']
        Nodedescribe = data['node_describe']
        print(NodeName,Nodedescribe)
        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS = req['ID']
        create_time_stamp = req['create_time_stamp']
        # 把时间戳换成时间
        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
        # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
        token_str = str(IDS) + str(create_time_stamp)
        node_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
        # ------------------------------------------
        DecisionNodeInfo.objects.create(
            ID = IDS,
            NodeToken = node_token,
            NodeName = NodeName,
            Nodedescribe = Nodedescribe,
            NodeVersion = 1,
            create_time = create_time
        )
        return HttpResponse(200)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

#获取单个节点信息（没用）
# def getnodeinfo(request):
#     try:
#         data = request.POST
#         process = data['proposal_process']
#         dninfo = DecisionNodeInfo.objects.filter(NodeName=process).values()
#         dninfo = list(dninfo)[0]
#         datalist = {
#             "dninfo": dninfo
#         }
#         return HttpResponse(json.dumps(datalist,cls=ComplexEncoder))
#     except Exception as e:
#         print(e)
#         print('行号', e.__traceback__.tb_lineno)

def GetExcept(request):
    alls = DailyPerformance_Basic.objects.all().values()
    alls = list(alls)
    tmp = []
    for i in alls:
        if i['expect']:
            tmp.append(i['expect'])

    high_exp = max(tmp)
    now_exp = tmp[-1]

    expinfo = {
        "high_exp": high_exp,
        "now_exp": now_exp
    }
    
    return HttpResponse(json.dumps(expinfo,cls=ComplexEncoder))


# 提案动态页面的数据来源
def ProposalView(request,propID):
    try:
        proposalData = Proposals.objects.filter(ID=propID).values()
        proposalData = list(proposalData)[0]

        if proposalData['proposal_type'] == 'Milestone':
            pc = json.loads(proposalData['proposal_content'])
            # 把填充后的放回去
            proposalData['proposal_content'] = pc
        elif proposalData['proposal_type'] == 'Adjudication':
            pc = json.loads(proposalData['proposal_content'])
            proposalData['proposal_content'] = pc
        elif proposalData['proposal_type'] == 'Consensus':
            pc = json.loads(proposalData['proposal_content'])
            proposalData['proposal_content'] = pc

        return render(request,'proposal.html',{'propdata':proposalData})
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def ConstitutionView(request,consID):
    constitutionlData = ConstitutionOffice.objects.filter(ID=consID).values()
    constitutionlData = constitutionlData[0]

    return render(request,'constitution.html',{'consdata':constitutionlData})

# 动态生成的 agree 页面
def AgreementView(request,agreeID):

    agreementlData = PaxosAgree.objects.filter(constitution_ID=agreeID).values()
    agreementlData = list(agreementlData)
    return render(request,'agreement.html',{'agreedata':agreementlData})


def ProposalCreate(request):
    if request.is_ajax():
        try:
            data = request.POST
            # 找ID服务器获取ID---------------------------
            headers = {"content-type":"application/x-www-form-urlencoded"}
            url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
            req = requests.post(url,headers=headers)
            # 用这个方式获取内容
            req = json.loads(req.text)
            IDS = req['ID']
            create_time_stamp = req['create_time_stamp']
            # 把时间戳换成时间
            create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
            # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
            token_str = str(IDS) + str(create_time_stamp)
            proposal_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
            # ------------------------------------------
            proposal_type = data['proposal_type']
            proposal_name = data['proposal_name']
            proposal_content = data['proposal_content']
            proposal_status = 'open'
            constitution_ID = int(data['constitution_id'])
            constitution_name = data['constitution_name']
            # 获取部门信息
            consinfo = ConstitutionOffice.objects.filter(ID=constitution_ID).values()
            consinfo = list(consinfo)[0]
            duty_dpm = consinfo['duty_dpm']
            duty_dpm_ID = consinfo['duty_dpm_ID']
            
            op_result = Proposals.objects.create(
                ID = IDS,\
                proposal_name = proposal_name,\
                proposal_token = proposal_token,\
                proposal_type = proposal_type,\
                proposal_content = proposal_content,\
                proposal_status = proposal_status,\
                constitution_ID = constitution_ID,\
                constitution_name = constitution_name,\
                duty_dpm = duty_dpm,\
                duty_dpm_ID = duty_dpm_ID,\
                proposal_process = 'D1',\
                create_time = create_time
            )
            
            # 执行创建一个共识确认的任务
            # proposal_info = ConstitutionOffice.objects.filter(ID=constitution_ID).values()
            # duty_dpm = list(proposal_info)[0]['duty_dpm']
            # duty_dpm_ID = list(proposal_info)[0]['duty_dpm_ID']
            # task_dec = '%s 号提案决策' %IDS
            # task_info = {
            #     'taskname': proposal_name,\
            #     'task_describe': task_dec,\
            #     'duty_dpm': duty_dpm_ID,\
            #     'duty_dpm_name': duty_dpm,\
            #     'expect_date': 7,\
            #     'price': 100,\
            #     'cons_id': constitution_ID
            # }

            # headers = {"content-type":"application/x-www-form-urlencoded"}
            # url = 'http://127.0.0.1:8111/CreativeBroker/TaskCreate/'
            # req = requests.post(url,json=task_info,headers=headers)

            return HttpResponse(200)

        except Exception as e:
            print(e)
            print('行号', e.__traceback__.tb_lineno)
            raise

def ProposalEdit(request):
    try:
        data = request.POST
        propID = data['prop_id']
        proposal_name = data['proposal_name']
        proposal_zone = data['pz']
        proposal_content = data['proposal_content']
        
        op_result = Proposals.objects.filter(ID=propID).update(
            proposal_name = proposal_name,\
            proposal_type = proposal_zone,\
            proposal_content = proposal_content,\
        )
        return HttpResponse(200)
    except Exception as e:
        print(e)

def D1_ProposalDecision(request):
    try:
        data = request.POST
        propID = data['propID']
        proposal_d1 = data['PD1_prop_re']
        proposal_dec = data['proStu']
        if proposal_dec == 'passed':
            op_result = Proposals.objects.filter(ID=propID).update(
                proposal_process = 'D2',\
                Course_D1 = proposal_d1,\
            )
            return HttpResponse(200)
        elif proposal_dec == 'deny':
            op_result = Proposals.objects.filter(ID=propID).update(
                proposal_status = 'deny',\
                proposal_process = 'D1',\
                Course_D1 = 'deny',\
            )
            return HttpResponse(200)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def D2_ProposalDecision(request):
    try:
        data = request.POST
        propID = data['propID']
        proposal_d2 = data['PD2_prop_cs']
        proposal_dec = data['proStu']
        if proposal_dec == 'passed':
            op_result = Proposals.objects.filter(ID=propID).update(
                proposal_process = 'D3',\
                Course_D2 = proposal_d2,\
            )
            return HttpResponse(200)
        elif proposal_dec == 'deny':
            op_result = Proposals.objects.filter(ID=propID).update(
                proposal_status = 'deny',\
                proposal_process = 'D2',\
                Course_D3 = 'deny',\
            )
            return HttpResponse(200)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def D3_ProposalDecision(request):
    try:
        data = request.POST
        propID = data['propID']
        proposal_d3 = data['PD3_prop_le']
        proposal_dec = data['proStu']
        if proposal_dec == 'passed':
            op_result = Proposals.objects.filter(ID=propID).update(
                proposal_process = 'D4',\
                Course_D3 = proposal_d3,\
            )
            return HttpResponse(200)
        elif proposal_dec == 'deny':
            op_result = Proposals.objects.filter(ID=propID).update(
                proposal_status = 'deny',\
                proposal_process = 'D3',\
                Course_D3 = 'deny',\
            )
            return HttpResponse(200)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def D4c_ProposalDecision(request):
    try:
        data = request.POST
        propID = data['propID']
  
        # 修改提案状态为in decision
        op_result = Proposals.objects.filter(ID=propID).update(
            proposal_status = 'in decision',\
        )
        return HttpResponse(200)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

# 具体改变章程的程序
def D4_ProposalDecision(request):
    try:
        data = request.POST
        propID = data['propID']
        proposal_d4 = data['PD4_prop_confirm']
        proposal_dec = data['proStu']
        propinfo = Proposals.objects.filter(ID=propID).values()
        consID = list(propinfo)[0]['constitution_ID']
        consinfo = ConstitutionOffice.objects.filter(ID=consID).values()
        consinfo = list(consinfo)[0]
    
        if proposal_dec == 'passed':
            # 获取版本
            version_list = json.loads( consinfo['constitution_version_list'] )
            if type(version_list) == int or len(version_list)==0:
                # 表示没有被编辑过,不用处理
                pass
            else:
                consversion = json.loads( consinfo['constitution_version_list'] ).keys()
                consversion = max(consversion, key=lambda x: int(x))
                version_info = version_list[consversion]
                consName = version_info['name']
                consDecr = version_info['describe']
                consLevel = version_info['level']
                consTerm = version_info['term']
                consStatus = version_info['status']
                cons_GSA = version_info['cons_GSA']
                cons_GSA_name = version_info['cons_GSA_name']

                consversion = int(consversion)
                # 判断一下版本等级，如果等级超过了Side，生成协议
                conscurLevel = consinfo['constitution_level']
                agreelist = ['L1','L2','L3']
                # 如果此时的版本和目标版本都是 unofficial，那就不需要进行，
                # 如果此时版本是unofficial，但目标版本发生跃迁，那么还会进行协议部署
                if conscurLevel=='unofficial' and consLevel in agreelist and consStatus != 'close':
                    # 此时以新版的信息部署，escaped_string是一个格式化过程
                    escaped_string = consTerm.replace('\\\\', '\\')
                    term = json.loads(escaped_string)
                    pattern = re.compile(r'(\d+)、(.*?)<\/p>')
                    matches = pattern.findall(term)
                    for i in matches:
                        # 找ID服务器获取ID---------------------------
                        headers = {"content-type":"application/x-www-form-urlencoded"}
                        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
                        req = requests.post(url,headers=headers)
                        req = json.loads(req.text)
                        IDS = req['ID']
                        create_time_stamp = req['create_time_stamp']
                        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
                        token_str = str(IDS) + str(create_time_stamp)
                        agree_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
                        # ------------------------------------------
                        agree_name = '%s第%s条%s号协议' %(consName,str(i[0]),IDS)
                        # 期望能够自动识别出协议类型，后续会用到，目前就空着吧
                        agree_type = ''
                        agree_l = consLevel
                        agree_content = i[1]
                        agree_No = i[0]

                        PaxosAgree.objects.create(
                            ID = IDS,\
                            constitution_ID = consID,\
                            agree_No = agree_No,\
                            agree_name = agree_name,\
                            agree_token = agree_token,\
                            agree_l = agree_l,\
                            agree_type = agree_type,\
                            agree_status = 'open',\
                            agree_content = agree_content,\
                            create_time = create_time
                        )
                elif conscurLevel in agreelist and consLevel in agreelist and consStatus != 'close':
                    # 表示目前已经部署协议，需要按照内容逐个匹配查看是否有变化，并修改协议等级
                    # 通过consID获取协议信息
                    agreeinfo = PaxosAgree.objects.filter(constitution_ID=consID).values()
                    agreeinfo = list(agreeinfo)
                    # 获取新内容的编号
                    escaped_string = consTerm.replace('\\\\', '\\')
                    term = json.loads(escaped_string)
                    pattern = re.compile(r'(\d+)、(.*?)<\/p>')
                    matches = pattern.findall(str(term))
                    matches_dict = {}
                    for m in matches:
                        matches_dict.setdefault(str(m[0]), m[1] )
                    
                    # 用于反向遍历
                    term_no_list = []
                    # 遍历判断需要剔除的协议
                    for terms in agreeinfo:
                        agreeno = str(terms['agree_No'])
                        agreeID = terms['ID']
                        agreeST = terms['agree_status']
                        if agreeno in matches_dict:
                            # 表示存在，开始对比
                            agree_cont = terms['agree_content']
                            new_agree_cont = matches_dict[agreeno]
                            if agree_cont != new_agree_cont:
                                # 更新协议
                                PaxosAgree.objects.filter(ID=agreeID).update(agree_content=new_agree_cont)
                        else:
                            # 表示不存在，剔除
                            # new_term 就是编号，判断matches_dict有的，new_term没有,而如果已经discord，则不处理
                            if agreeST == 'open':
                                now = timezone.now()
                                now_stamp = now.timestamp()
                                dead_time = datetime.datetime.fromtimestamp(now_stamp,pytz.timezone('UTC'))
                                PaxosAgree.objects.filter(ID=agreeID).update(agree_status='discord',dead_time=dead_time)
                        term_no_list.append(agreeno)
                        # 更新等级
                        PaxosAgree.objects.filter(ID=agreeID).update(agree_l=consLevel)
    
                    # 反向遍历来确认更新已有协议的状态
                    for new_term in matches_dict:
                        # 判断新编号有没有不存在于旧的，则新建
                        if new_term not in term_no_list:
                        # 找ID服务器获取ID---------------------------
                            headers = {"content-type":"application/x-www-form-urlencoded"}
                            url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
                            req = requests.post(url,headers=headers)
                            req = json.loads(req.text)
                            IDS = req['ID']
                            create_time_stamp = req['create_time_stamp']
                            create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
                            token_str = str(IDS) + str(create_time_stamp)
                            agree_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
                            # ------------------------------------------
                            agreeno = new_term
                            agree_name = '%s第%s条%s号协议' %(consName,agreeno,IDS)
                            agree_l = consLevel
                            agree_type = ''
                            agree_content = matches_dict[agreeno]
                            PaxosAgree.objects.create(
                                ID = IDS,\
                                constitution_ID = consID,\
                                agree_No = int(agreeno),\
                                agree_name = agree_name,\
                                agree_token = agree_token,\
                                agree_l = agree_l,\
                                agree_type = agree_type,\
                                agree_status = 'open',\
                                agree_content = agree_content,\
                                create_time = create_time
                            )

                elif conscurLevel=='unofficial' and consLevel=='unofficial':
                    pass

                op_result = ConstitutionOffice.objects.filter(ID=consID).update(
                    constitution_name = consName,\
                    constitution_status = consStatus,\
                    constitution_level = consLevel,\
                    constitution_describe = consDecr,\
                    constitution_term_describe = consTerm,\
                    constitution_version = consversion,\
                    duty_dpm = cons_GSA_name,\
                    duty_dpm_ID = cons_GSA,\
                )
                op_result_pm = ConstitutionValue_PM.objects.filter(ID=consID).update(
                    constitution_name = consName,\
                    constitution_status = consStatus,\
                    duty_dpm = cons_GSA,\
                )
                # 添加部门的可投提案
                op_result_ac = TreasuryInverstAccount.objects.filter(ID=consID).update(
                    constitution_name = consName,
                    constitution_status = consStatus,\
                )
            # 修改提案
            op_result = Proposals.objects.filter(ID=propID).update(
                proposal_process = 'D4',\
                Course_D4 = proposal_d4,\
                proposal_status = 'passed',\
            )

            return HttpResponse(200)
        elif proposal_dec == 'deny':
            # 删除
            # 获取版本
            version_list = json.loads( consinfo['constitution_version_list'] )
            if type(version_list) == 'int':
                pass
            else:
                consversion = json.loads( consinfo['constitution_version_list'] ).keys()
                preversion = max(consversion, key=lambda x: int(x))
                curversion = int( consinfo['constitution_version'] )
                # 不能是将此刻的版本删除，虽然不知道为什么会在回退时两个版本一致
                if curversion != preversion:
                    # 将新版本删除
                    version_list.pop(preversion)
                    op_result = ConstitutionOffice.objects.filter(ID=consID).update(
                        constitution_version_list = version_list,
                        constitution_status = 'open'
                    )

            op_result = Proposals.objects.filter(ID=propID).update(
                proposal_status = 'deny',\
                proposal_process = 'D4',\
                Course_D4 = 'deny',\
            )

            return HttpResponse(200)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def D4m_ProposalDecision(request):
    try:
        data = request.POST
        propID = data['propID']

        op_result = Proposals.objects.filter(ID=propID).update(
            proposal_process = 'D5',\
            proposal_status = 'mediate',\
        )
        return HttpResponse(200)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def D5_ProposalDecision(request):
    try:
        data = request.POST
        propID = data['propID']
        proposal_d5 = data['PD5_prop_mediate']
        op_result = Proposals.objects.filter(ID=propID).update(
            proposal_process = 'D5',\
            Course_D5 = proposal_d5,\
            proposal_status = 'in decision',\
        )
        return HttpResponse(200)
        
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def D5m_ProposalDecision(request):
    try:
        data = request.POST
        propID = data['propID']
        proposal_dec = data['proStu']
        if proposal_dec == 'passed':
            porpinfo = Proposals.objects.filter(ID=propID).values()
            porpinfo = list(porpinfo)[0]
            history = porpinfo['Course_history']
            h_Course_D1 = porpinfo['Course_D1']
            h_Course_D2 = porpinfo['Course_D2']
            h_Course_D3 = porpinfo['Course_D3']
            h_Course_D4 = porpinfo['Course_D4']
            h_Course_D5 = porpinfo['Course_D5']
            h_D1_to_D5 = {'D1':h_Course_D1,'D2':h_Course_D2,'D3':h_Course_D3,'D4':h_Course_D4,'D5':h_Course_D5,}
            now = timezone.now()
            now_stamp = now.timestamp()
            hist_time = datetime.datetime.fromtimestamp(now_stamp,pytz.timezone('UTC'))
            hist_time = str(hist_time)
            # 如果有，则追加历史
            if history and history != '2':
                history = json.loads(history)
                history.setdefault(hist_time,h_D1_to_D5)
            else:
                history = {hist_time: h_D1_to_D5}
            history = json.dumps(history)

            op_result = Proposals.objects.filter(ID=propID).update(
                proposal_process = 'D1',\
                proposal_status = 'open',\
                Course_history = history,\
                Course_D1 = '',\
                Course_D2 = '',\
                Course_D3 = '',\
                Course_D4 = '',\
                Course_D5 = '',\
                
            )
            return HttpResponse(200)
        elif proposal_dec == 'deny':
            op_result = Proposals.objects.filter(ID=propID).update(
                proposal_status = 'passed',\
                proposal_process = 'D4',\
            )
            return HttpResponse(200)
        
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)


def ConstitutionCreate(request):
    try:
        data = request.POST
        cons_name = data['cons_name']
        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS = req['ID']
        create_time_stamp = req['create_time_stamp']
        # 把时间戳换成时间
        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
        # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
        token_str = str(IDS) + str(create_time_stamp)
        cons_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
        # ------------------------------------------

        cons_describe = data['cons_describe']
        # 新建cons 不会立刻生效，需要进程推进
        cons_term_describe = data['cons_term']
        duty_dpm = data['cons_GSA_name']
        duty_dpm_id = int(data['cons_GSA'])
        cons_status = 'open'
        version_list = { '1':{'name':cons_name,'status':cons_status,'level':'unofficial','describe':cons_describe,'term':cons_term_describe} }
        version_list = json.dumps(version_list)
        
        op_result = ConstitutionOffice.objects.create(
            ID = IDS,\
            constitution_name = cons_name,\
            constitution_describe = cons_describe,\
            constitution_term_describe = cons_term_describe,\
            constitution_token = cons_token,\
            duty_dpm = duty_dpm,\
            duty_dpm_ID = duty_dpm_id,\
            constitution_status = cons_status,\
            constitution_level = 'L3',\
            constitution_version = 1,\
            constitution_version_list = version_list,\
            visible = True,\
            create_time = create_time
        )
        print('ConstitutionOffice成功')
        op_result_pm = ConstitutionValue_PM.objects.create(
            ID = IDS,\
            constitution_name = cons_name,\
            constitution_token = cons_token,\
            duty_dpm = duty_dpm_id,\
            constitution_status = cons_status,\
            constitution_fullvalue = 0,\
            constitution_price = 0,\
            create_time = create_time
        )
        print('ConstitutionValue_PM成功')
        # 添加部门的可投提案
        op_result_ac = TreasuryInverstAccount.objects.create(
            ID = IDS,\
            constitution_name = cons_name,
            constitution_token = cons_token,\
            power_balance = 0,
            constitution_status = 'open',\
            create_time = create_time
        )
        print('TreasuryInverstAccount成功')
        # # # 创建章程事务链
        # # # 找ID服务器获取ID---------------------------

        OmniTaskChain.objects.create(
            ConstitutionID = IDS,\
            ConstitutionName = cons_name,\
            Owned_Power = 0,\
            TaskChain = '',\
        )
        print('TaskC成功')

        
        return HttpResponse(200)
    except Exception as e:
        print('行号', e.__traceback__.tb_lineno)
        print('cons',e)
        raise

# 不会进行真实的更改
def ConstitutionEdit(request):
    try:
        data = request.POST
        consID = data['consID']
        consName = data['consName']
        consDecr = data['consDecr']
        consTerm = json.dumps(data['consTerm'])
        propID = data['propID']
        cons_GSA = data['cons_GSA']
        cons_GSA_name = data['cons_GSA_name']

        # 获取版本
        consinfo = ConstitutionOffice.objects.filter(ID=consID).values()
        consinfo = list(consinfo)[0]
        
        # 状态用于判断
        status = consinfo['constitution_status']
        level = consinfo['constitution_level']
        # 如果在一个提案范围内反复修改，那么只会基于最后一个版本的修改
        # 可以通过in decision状态判断，第一次修改会置于in decision状态
        version_list = json.loads( consinfo['constitution_version_list'] )
        consversion = json.loads( consinfo['constitution_version_list'] ).keys()
        if status == 'open':
            preversion = int(max(consversion, key=lambda x: int(x)) ) + 1
            status = 'open' # 将下一个版本置为open，可以在D4流程中与关闭章程形成判断关系
            version_list.setdefault( str(preversion),{'name':consName,'status':status,'level':level,'describe':consDecr,'term':consTerm, 'cons_GSA':cons_GSA, 'cons_GSA_name':cons_GSA_name} )
        elif status == 'in decision':
            # 如果没有提交，则是in decision，则基于现有版本update
            preversion = max(consversion, key=lambda x: int(x))
            # 如果是修改中，那么新版的其余信息不变
            version_info = version_list[preversion]
            level = version_info['level']
            status = 'open'
            version_list.update( {str(preversion) :{'name':consName,'status':status,'level':level,'describe':consDecr,'term':consTerm, 'cons_GSA':cons_GSA, 'cons_GSA_name':cons_GSA_name}} )

        version_list = json.dumps(version_list)
        #只增加一个新的版本，而只有在同意时才会真正迭代，如果拒绝了，删除新版本

        # 编辑、改变等级、关闭章程，都会将提案状态改变
        op_result = ConstitutionOffice.objects.filter(ID=consID).update(
            constitution_version_list = version_list,
            constitution_status = 'in decision'
        )

        return HttpResponse(200)
    except Exception as e:
        print('行号', e.__traceback__.tb_lineno)
        print('cons',e)
        raise

def PerformanceCreate(request):
    try:
        data = request.POST

        datetime = data['datetime'][0:10]  # 传来的是字符串，所以直接切片就行
        sleep = data['sleep']
        constitutions = data['constitutions']
        flowability = data['flowability']

        foodstuff = data['foodstuff']
        store = data['store']
        traffic = data['traffic']
        income = data['income']

        up = data['up']
        down = data['down']
        expect = data['expect']
        vitality =data['vitality']

        op_result = DailyPerformance_Basic.objects.create(
            dates = datetime,\
            sleep = sleep,\
            constitutions = constitutions,\
            flowability = flowability,\
            foodstuff = foodstuff,\
            store = store,\
            traffic = traffic,\
            income = income,\
            up = up,\
            down = down,\
            expect = expect,\
            vitality = vitality
        )
        return HttpResponse(200)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def AgreementAdd(request):
    data = request.POST
    agreeID = data['agreeID']
    addagreeOptions = data['addagreeOptions']
    agree_add_describe = data['agree_add_describe']
    try:
        # 更新执行库，如果这里报错了表示创建任务失败
        Ex_Adjudication.objects.create(
            agreeID = agreeID,\
            addagreeOptions = addagreeOptions,\
            agree_add_describe = agree_add_describe,\
        )
    except Exception as e:
        print(e)
        return HttpResponse(502)
    return HttpResponse(201)        

# 关闭章程
def ConstitutionClose(request):
    data = request.POST
    consID = data['consID']

    try:
        # 这里只添加一个关闭的版本，并没有完全关闭
        consinfo = ConstitutionOffice.objects.filter(ID=consID).values()
        consinfo = list(consinfo)[0]
        
        # 其余信息保持不变
        consName = consinfo['constitution_name']
        consDecr = consinfo['constitution_describe']
        consTerm = consinfo['constitution_term_describe']
        level = consinfo['constitution_level']
        status = consinfo['constitution_status']

        version_list = json.loads( consinfo['constitution_version_list'] )
        if type(version_list) == int or len(version_list)==0:
            # 老版本迁移会出现空的情况，所以我们在这里直接制作第一版
            cons_name = consinfo['constitution_name']
            cons_describe = consinfo['constitution_describe']
            cons_term_describe = consinfo['constitution_term_describe']
            cons_status = 'close'
            cons_name = consinfo['constitution_name']
            version_old_list = {}
            version_old_list.setdefault( str(1),{'name':cons_name,'status':cons_status,'level':1,'describe':cons_describe,'term':cons_term_describe} )
            version_list = version_old_list

            op_result = ConstitutionOffice.objects.filter(ID=consID).update(
                constitution_name = cons_name,\
                constitution_describe = cons_describe,\
                constitution_term_describe = cons_term_describe,\
                constitution_status = cons_status,\
                constitution_level = 'L3',\
                constitution_version = 1,\
                constitution_version_list = json.dumps(version_old_list),\
            )
        # 有个BUG，如果你是旧版本，你就关闭不了章程了
        else:
            consversion = json.loads( consinfo['constitution_version_list'] ).keys()
            if status == 'open':
                preversion = int(max(consversion, key=lambda x: int(x)) ) + 1
                status = 'close' # 将下一个版本置为关闭
                version_list.setdefault( str(preversion),{'name':consName,'status':status,'level':level,'describe':consDecr,'term':consTerm} )
            elif status == 'in decision':
                preversion = max(consversion, key=lambda x: int(x))
                # 如果是修改中，那么新版的其余信息不变
                version_info = version_list[preversion]
                consName = version_info['name']
                level = version_info['level']
                consDecr = version_info['describe']
                consTerm = version_info['term']

                status = 'close' # 将下一个版本置为关闭
                version_list.update( {str(preversion) :{'name':consName,'status':status,'level':level,'describe':consDecr,'term':consTerm}} )

        version_list = json.dumps(version_list)
        #只增加一个新的版本，而只有在同意时才会真正迭代，如果拒绝了，删除新版本
        op_result = ConstitutionOffice.objects.filter(ID=consID).update(
            constitution_version_list = version_list,
            constitution_status = 'in decision'
        )
        return HttpResponse(201)

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
     

# 改变章程等级
def ConstitutionChangeLevel(request):
    data = request.POST
    consID = data['consID']
    ConsLevel = data['ConsLevel']

    # 有个BUG，如果你先选择的关闭章程，然后选择了改变等级，那么就关闭不了
    try:
        # 这里只添加一个关闭的版本，并没有完全关闭
        consinfo = ConstitutionOffice.objects.filter(ID=consID).values()
        consinfo = list(consinfo)[0]
        
        # 其余信息保持不变
        consName = consinfo['constitution_name']
        consDecr = consinfo['constitution_describe']
        consTerm = consinfo['constitution_term_describe']
        status = consinfo['constitution_status']

        version_list = json.loads( consinfo['constitution_version_list'] )
        consversion = json.loads( consinfo['constitution_version_list'] ).keys()
        if status == 'open':
            preversion = int(max(consversion, key=lambda x: int(x)) ) + 1
            status = 'open' # 将下一个版本置为关闭
            version_list.setdefault( str(preversion),{'name':consName,'status':status,'level':ConsLevel,'describe':consDecr,'term':consTerm} )
        elif status == 'in decision':
            preversion = max(consversion, key=lambda x: int(x))
            # 如果是修改中，那么新版的其余信息不变
            version_info = version_list[preversion]
            consName = version_info['name']
            consDecr = version_info['describe']
            consTerm = version_info['term']
            status = 'open' # 将下一个版本置为关闭
            version_list.update( {str(preversion) :{'name':consName,'status':status,'level':ConsLevel,'describe':consDecr,'term':consTerm}} )

        version_list = json.dumps(version_list)
        #只增加一个新的版本，而只有在同意时才会真正迭代，如果拒绝了，删除新版本
        op_result = ConstitutionOffice.objects.filter(ID=consID).update(
            constitution_version_list = version_list,
            constitution_status = 'in decision'
        )
        return HttpResponse(201)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

# 备忘录
def MemoView(request, memopageID=None):
    """
    处理备忘录视图的两种情况：
    备忘录视图里的 ID 的 备忘录页的 ID
    1. 不带ID访问 (/MemoView/) - 返回第一条记录
    2. 带ID访问 (/MemoView/123/) - 返回指定ID的记录
    """
    try:
        if memopageID is None:
            # 情况1：不带ID访问，获取第一条记录
            memoData = Memo.objects.all().values()
            memoData = list(memoData)[0]  # 转换为列表格式保持一致性
            # 获取这条备忘录的首页
            memopageData = MemoPage.objects.filter(page_name='后续事项').values()
            memopageData = list(memopageData)[0]
            if not memoData:
                return render(request, 'memo.html', {'memoData': memoData,'memopageData':memopageData})
            
        else:
            # 情况2：带ID访问，获取指定记录
            memopageData = MemoPage.objects.filter(ID=memopageID).values()
            memopageData = list(memopageData)[0]
            memo_ID = memopageData['memo_ID']

            memoData = list(Memo.objects.filter(ID=memo_ID).values())
            memoData = list(memoData)[0]
            if not memoData:
                # 如果找不到指定ID的记录，返回第一条记录
                memoData = Memo.objects.all().values()
                memoData = list(memoData)[0]  # 转换为列表格式保持一致性
                # 获取这条备忘录的首页
                memopageData = MemoPage.objects.filter(page_name='后续事项').values()
                memopageData = list(memopageData)[0]
                if not memoData:
                    return render(request, 'memo.html', {'memoData': memoData,'memopageData':memopageData})
                
        print(memoData,memopageData)

        return render(request, 'memo.html', {'memoData': memoData,'memopageData':memopageData})
        
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        # 处理可能的异常
        print(f"Error in MemoView: {str(e)}")
        return render(request, 'memo.html', {'memoData': []})

# 备忘录目录
def TableMemo(request):
    memoData = Memo.objects.all().values()
    memoData = list(memoData)

    memo_page_data = MemoPage.objects.all().values()
    memo_page_data = list(memo_page_data)

    mm_data = {
        'mm_data': memoData,
        'mm_page_data': memo_page_data
    }
    return HttpResponse(json.dumps(mm_data,cls=ComplexEncoder))


def CreateMemo(request):
    try:
        # 获取表单数据
        data = request.POST
        print(data)
        memo_name = data['memo_name']
        memo_description = data['memo_description']
        
        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS = req['ID']
        create_time_stamp = req['create_time_stamp']
        # 把时间戳换成时间
        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
        # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
        token_str = str(IDS) + str(create_time_stamp)
        cons_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
        # ------------------------------------------
            
        # 创建新的备忘录
        new_memo = Memo.objects.create(
            ID = IDS,
            name = memo_name,
            description = memo_description,
            create_time = create_time,
        )
        # 创建新备忘录默认带一个后续事项的页


        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS_page = req['ID']
        create_time_stamp_page = req['create_time_stamp']
        # 把时间戳换成时间
        create_time_page = datetime.datetime.fromtimestamp(create_time_stamp_page,pytz.timezone('UTC'))
        # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
        token_str = str(IDS_page) + str(create_time_stamp_page)
        cons_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
        # ------------------------------------------
        MemoPage.objects.create(
            ID = IDS_page,
            memo_ID = IDS,
            page_name = '后续事项',
            page_content = '此页是备忘录默认的首页，你可以在这里记录你的备忘事项',
            create_time = create_time_page,
        )

        memo_data = {
            'memoid' : IDS,
            'memopageID' : IDS_page,
            'memo_name' : memo_name,
            'memo_description' : memo_description,
        }

        # 返回成功响应
        return HttpResponse(json.dumps(memo_data,cls=ComplexEncoder))
        
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def CreateMemoPage(request):
    try:
        data = request.POST
        memo_ID = data['memo_ID']
        page_name = data['page_name']

        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS_page = req['ID']
        create_time_stamp_page = req['create_time_stamp']
        # 把时间戳换成时间
        create_time_page = datetime.datetime.fromtimestamp(create_time_stamp_page,pytz.timezone('UTC'))
        # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
        token_str = str(IDS_page) + str(create_time_stamp_page)
        cons_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
        # ------------------------------------------

        MemoPage.objects.create(
            ID = IDS_page,
            memo_ID = memo_ID,
            page_name = page_name,
            page_content = '',
            create_time = create_time_page,
        )

        page_data = {
            'page_ID' : IDS_page,
            'page_name' : page_name,
        }

        return HttpResponse(json.dumps(page_data,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def AddMemoIssue(request):
    try:
        data = request.POST
        memo_page_id = data['memo_page_id']
        content = data['content']
        print(memo_page_id,content)
        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS = req['ID']
        create_time_stamp = req['create_time_stamp']
        # 把时间戳换成时间
        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
        # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
        token_str = str(IDS) + str(create_time_stamp)
        cons_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
        # ------------------------------------------

        MemoIssue.objects.create(
            ID = IDS,
            memo_page_id = memo_page_id,
            issue_content = content,
            issue_status = 'open',
            create_time = create_time,
        )

        issue_data = {
            'issue_ID' : IDS,
            'issue_content' : content,
            'issue_status' : 'open',
        }
        return HttpResponse(json.dumps(issue_data,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def ChangeMemoIssue(request):
    try:
        data = request.POST
        issue_id = data['issue_id']
        issue_status = data['issue_status']
        print(issue_id,issue_status,'issue_id,issue_status')
        MemoIssue.objects.filter(ID=issue_id).update(issue_status=issue_status)
        return HttpResponse(201)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def DelMemoIssue(request):
    try:
        data = request.POST
        issue_id = data['issue_id']
        MemoIssue.objects.filter(ID=issue_id).delete()
        return HttpResponse(201)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def GetMemoIssue(request):
    try:

        # pending 表示未完成
        # completed 表示已完成
        data = request.POST
        print(data)
        memo_page_id = data['memo_page_id']
        issue_data = MemoIssue.objects.filter(memo_page_id=memo_page_id).values()
        issue_data = list(issue_data)

        data = {
            'issue_data' : issue_data,
        }
        print(data)
        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def GetUnfinishedIssues(request):
    try:
        data = request.POST
        print(data)
        memo_id = data['memo_id']
        memo_page = MemoPage.objects.filter(
            memo_ID=memo_id,
            page_name='后续事项'
        ).values()
        memo_page = list(memo_page)[0]
        # 获取该页面下所有未完成的事项
        unfinished_issues = MemoIssue.objects.filter(
            memo_page_id=memo_page['ID'],
            issue_status='completed'  # 假设'pending'表示未完成状态
        ).order_by('create_time').values()
        unfinished_issues = list(unfinished_issues)

        data = {
            'unfinished_issues' : unfinished_issues,
        }
        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)   

def ConferenceView(request,conf_id):
    try:
        confData = Conference.objects.filter(ID=conf_id).values()
        confData = list(confData)[0]
        agendaData = ConferenceAgenda.objects.filter(conference_ID=conf_id).values()
        agendaData = list(agendaData)   

        return render(request, 'conference.html', {'confData': confData,'agendaData':agendaData})
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def CreateConference(request):
    try:
        data = request.POST
        conf_name = data['conf_name']
        end_time = data['end_time']
        memo_id = data['memo_id']
        priority = data['priority']
        cons_id = data['cons_id']
        issue_ids = data['issue_ids']
        if issue_ids:
            issue_ids = json.loads(issue_ids)
        else:
            issue_ids = []

        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS = req['ID']
        create_time_stamp = req['create_time_stamp']
        # 把时间戳换成时间
        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
        # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
        token_str = str(IDS) + str(create_time_stamp)
        cons_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
        # ------------------------------------------

        # 获取cons 和 memo 名称
        cons_data = ConstitutionOffice.objects.filter(ID=cons_id).values()
        cons_data = list(cons_data)[0]
        cons_name = cons_data['constitution_name']

        memo_data = Memo.objects.filter(ID=memo_id).values()
        memo_data = list(memo_data)[0]
        memo_name = memo_data['name']

        Conference.objects.create(
            ID = IDS,
            cons_id = cons_id,
            cons_name = cons_name,
            conference_memo_id = memo_id,
            conference_memo_name = memo_name,
            conference_name = conf_name,
            conference_end_time = end_time,
            create_time = create_time,
            conference_priority = priority,
            conference_status = 'open',
        )

        data = {
            'conf_id' : IDS,
            'create_time' : create_time,
            'cons_name' : cons_name,
            'cons_id' : cons_id,
            'memo_name' : memo_name,
        }

        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def TableConference(request):
    try:
        print('TableConference')
        conference_data = Conference.objects.all().values()
        conference_data = list(conference_data)
        data = {
            'conference_data' : conference_data,
        }
        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)


def TableConference_for_cons(request):
    try:
        data = request.POST
        cons_id = data['consID']
        conference_data = Conference.objects.filter(cons_id=cons_id).values()
        conference_data = list(conference_data)

        data = {    
            'conference_data' : conference_data,
        }
        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def TableConferenceAgenda_for_conf(request):
    try:
        data = request.POST
        conf_id = data['confID']
        agenda_data = ConferenceAgenda.objects.filter(conference_ID=conf_id).values()
        agenda_data = list(agenda_data)

        data = {
            'agenda_data' : agenda_data,
        }

        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def CreateConferenceAgenda(request):
    try:
        data = request.POST
        conference_id = data['conference_id']
        title = data['title']
        description = data['description']

        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS = req['ID']
        create_time_stamp = req['create_time_stamp']
        # 把时间戳换成时间
        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
        # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
        token_str = str(IDS) + str(create_time_stamp)
        cons_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
        # ------------------------------------------

        ConferenceAgenda.objects.create(
            ID = IDS,
            conference_ID = conference_id,
            agenda_title = title,
            agenda_content = description,
            agenda_status = 'open',
            agenda_decision = 'pending',
            create_time = create_time,
        )

        data = {
            'agenda_id' : IDS,
            'create_time' : create_time,
        }

        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def AddConferenceAgendaTodo(request):
    try:
        data = request.POST
        agenda_id = data['topicId']
        content = data['content']

        agenda_todo = ConferenceAgendaTodo.objects.create(
            agenda_id = agenda_id,
            content = content,
        )

        data = {
            'agenda_todo_id' : agenda_todo.ID,
        }

        return HttpResponse(json.dumps(data,cls=ComplexEncoder))

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def DeleteTopicTodo(request):
    try:
        data = request.POST
        agenda_todo_id = data['todo_id']
        ConferenceAgendaTodo.objects.filter(ID=agenda_todo_id).delete()

        return HttpResponse(201)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

'''
会议状态：
open 会议进行中
ended 会议结束

议题状态：
pending 待决策
decided 已决策

议题事件状态：
无

备忘事件状态：
pending 待决策
completed 已决策

'''

def DecideTopic(request):
    try:
        data = request.POST
        topic_id = data['topic_id']
        decision = data['decision']
        print(topic_id,decision,'topic_id,decision')
        # decided 以决策
        # pending 待决策
        # approve 通过
        # reject 驳回
        # 决策后，更新议题状态
        ConferenceAgenda.objects.filter(ID=topic_id).update(
            agenda_decision=decision,
            agenda_status='decided'
        )
        # 议题决策后不会立刻执行，需要等待会议结束
        return HttpResponse(201)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def EditAgendaContent(request):
    try:
        data = request.POST
        agenda_id = data['agenda_id']
        content = data['content']
        ConferenceAgenda.objects.filter(ID=agenda_id).update(agenda_content=content)
        return HttpResponse(201)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def GetConferenceAgendaTodo(request):
    try:
        data = request.POST
        agenda_id = data['agenda_id']
        print(agenda_id,'agenda_id')
        todo_data = ConferenceAgendaTodo.objects.filter(agenda_id=agenda_id).values()
        todo_data = list(todo_data)

        data = {
            'todo_data' : todo_data,
        }
        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def GetConferenceStatus(request):
    try:
        data = request.POST
        conf_id = data['conference_id']
        total_topics = ConferenceAgenda.objects.filter(
            conference_ID=conf_id
        ).count()
        
        decided_topics = ConferenceAgenda.objects.filter(
            conference_ID=conf_id,
            agenda_status='decided'
        ).count()
        

        data = {
            'total_topics' : total_topics,
            'decided_topics' : decided_topics,
        }
        print(data,'data111')

        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
    

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def EndConference(request):
    try:
        conference_id = request.POST.get('conference_id')
        
        with transaction.atomic():  # 开启事务
            # 获取会议信息并加锁
            conference = Conference.objects.select_for_update().get(ID=conference_id)
            
            # 检查会议状态
            # if conference.conference_status == 'ended':
            #     return JsonResponse({
            #         'status': 'error',
            #         'message': '会议已经结束'
            #     })
            
            # 创建新的备忘录页面
            # 找ID服务器获取ID---------------------------
            headers = {"content-type":"application/x-www-form-urlencoded"}
            url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
            req = requests.post(url,headers=headers)
            # 用这个方式获取内容
            req = json.loads(req.text)
            IDS = req['ID']
            create_time_stamp = req['create_time_stamp']
            # 把时间戳换成时间
            create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
            # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
            token_str = str(IDS) + str(create_time_stamp)
            cons_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
            # ------------------------------------------
            page_title = f"{conference.conference_name}_{timezone.now().strftime('%Y%m%d')}"
            memo_page = MemoPage.objects.create(
                ID=IDS,
                memo_ID=conference.conference_memo_id,
                page_name=page_title,
                page_content='',
                from_conference=True,
                create_time=create_time,
            )
            
            # 生成会议头部信息
            content_parts = []
            content_parts.append(f"# {conference.conference_name}")
            content_parts.append(f"会议时间：{conference.create_time.strftime('%Y-%m-%d %H:%M:%S')}")
            content_parts.append(f"结束时间：{timezone.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            
            # 获取所有议题（使用select_related优化查询）
            agendas = ConferenceAgenda.objects.filter(
                conference_ID=conference.ID
            ).order_by('ID').select_related()
            
            # 检查是否所有议题都已决策
            undecided_agendas = agendas.filter(agenda_status='pending')
            if undecided_agendas.exists():
                raise ValueError('存在未决策的议题，无法结束会议')
            
            # 遍历议题生成内容
            for index, agenda in enumerate(agendas, 1):
                # 添加议题文本信息
                content_parts.append(f"""
                    <div class="agenda-section">
                        <div class="agenda-content">
                            <h2>议题 {index}: {agenda.agenda_title}</h2>
                            <p class="agenda-text">{agenda.agenda_content}</p>
                            <p class="decision-result">决策结果：<span class="{'approved' if agenda.agenda_decision == 'approve' else 'rejected'}">
                                {'通过' if agenda.agenda_decision == 'approve' else '否决'}</span></p>
                        </div>
                    """)

                # 获取议题的待办事项
                todos = ConferenceAgendaTodo.objects.filter(agenda_id=agenda.ID)
                if todos.exists():
                    # 如果议题通过，创建待办事项容器和MemoIssue
                    if agenda.agenda_decision == 'approve':
                        # 添加待办事项区域
                        content_parts.append(f"""
                                    <div class="todo-section">
                                <h3>要求输出：</h3>
                                <ul class="todo-list" data-agenda-id="{agenda.ID}"></ul>
                            </div>
                        """)
                    

                        for todo in todos:
                            # 从ID服务器获取ID
                            headers = {"content-type": "application/x-www-form-urlencoded"}
                            url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
                            req = requests.post(url, headers=headers)
                            req_data = json.loads(req.text)
                            
                            # 获取ID和时间戳
                            issue_id = req_data['ID']
                            create_time_stamp = req_data['create_time_stamp']
                            
                            # 转换时间戳为UTC时间
                            create_time = datetime.datetime.fromtimestamp(
                                create_time_stamp,
                                pytz.timezone('UTC')
                            )
                            # 生成token
                            token_str = str(issue_id) + str(create_time_stamp)
                            cons_token = hashlib.new('sha256', token_str.encode('utf-8')).hexdigest()
                            
                            # 创建MemoIssue
                            MemoIssue.objects.create(
                                ID=issue_id,  # 使用从服务器获取的ID
                                memo_page_id=memo_page.ID,
                                issue_agenda_id=agenda.ID,
                                issue_content=f"来自会议：{conference.conference_name}\n"
                                            f"议题：{agenda.agenda_title}\n"
                                            f"要求：{todo.content}",
                                issue_status='pending',
                                create_time=create_time,
                            )
                    

                content_parts.append("</div>\n")  # 关闭agenda-section
            
            # 更新备忘录页面内容
            memo_page.page_content = "\n".join(content_parts)
            memo_page.save()
            
            # 更新会议状态
            now = timezone.now()
            conference.conference_status = 'ended'
            conference.conference_end_time = now
            conference.save()
            
            # 记录会议结束日志（如果有日志表的话）
            # ConferenceLog.objects.create(
            #     conference_id=conference.id,
            #     action='end',
            #     action_time=now
            # )
        
        data = {
            'memo_page_id' : memo_page.ID,
        }

        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
        
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def GetAgendaTodoList(request):
    try:
        data = request.POST
        agenda_id = data['agenda_id']
        # 获取议题相关的所有MemoIssue
        todos = MemoIssue.objects.filter(issue_agenda_id=agenda_id).values()
        todos = list(todos)

        data = {
            'todos' : todos,
        }

        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
        
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def SaveMemoContent(request):
    try:
        data = request.POST
        memo_page_id = data['memo_page_id']
        content = data['content']
        MemoPage.objects.filter(ID=memo_page_id).update(page_content=content)
        return HttpResponse(201)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)


def StrategyView(request,str_id):
    try:
        strData = Strategy.objects.filter(ID=str_id).values()
        strData = list(strData)[0]

        return render(request, 'strategy.html', {'strData':strData})
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def TableStrategy_for_cons(request):
    try:
        data = request.POST
        cons_id = data['consID']
        strategy_list = Strategy.objects.filter(cons_id=cons_id).values()
        strategy_list = list(strategy_list)

        data = {
            'strategy_list' : strategy_list,
        }
        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def GetAllStrategy_for_cons(request):
    try:
        data = request.POST
        cons_id = data['constitution_id']
        strategy_list = Strategy.objects.filter(cons_id=cons_id).values()
        strategy_list = list(strategy_list)

        data = {
            'strategy_list' : strategy_list,
        }
        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)


def GetSituationlist_for_strategy(request):
    try:
        data = request.POST
        strategy_id = data['strategy_id']
        situation_list = StrategySituation.objects.filter(strategy_ID=strategy_id).order_by('-create_time').values()
        situation_list = list(situation_list)

        situation_group_list = StrategySituationGroup.objects.filter(strategy_ID=strategy_id).order_by('-create_time').values()
        situation_group_list = list(situation_group_list)

        data = {
            'situation_list' : situation_list,
            'situation_group_list' : situation_group_list,
        }
        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)


def DeleteSituation(request):
    """
    删除节点及其所有子节点
    """
    try:
        data = request.POST
        node_id = data['situation_id']

        print(node_id,'node_id,strategy_id')

        # 递归获取所有子节点ID
        def get_all_child_ids(node_id, collected_ids=None):
            if collected_ids is None:
                collected_ids = set()
            
            # 获取直接子节点
            children = StrategySituation.objects.filter(parents_ID=node_id)
            for child in children:
                child_id = child.ID
                collected_ids.add(child_id)
                # 递归获取子节点的子节点
                get_all_child_ids(child_id, collected_ids)
            
            return collected_ids

        # 开始数据库事务
        with transaction.atomic():
            # 1. 获取所有需要删除的节点ID（包括子节点）
            all_node_ids = get_all_child_ids(node_id)
            # 添加当前节点ID
            all_node_ids.add(int(node_id))

            # 2. 检查是否是根节点
            node = StrategySituation.objects.get(ID=node_id)
            if node.situation_is_root:
                # 如果是根节点，同时删除对应的情势组
                StrategySituationGroup.objects.filter(
                    ID=node_id,
                ).delete()

            # 3. 删除所有相关节点
            StrategySituation.objects.filter(ID__in=all_node_ids).delete()

            # 4. 返回所有被删除的节点ID
            return JsonResponse({
                'success': True,
                'message': '删除成功',
                'deleted_ids': list(all_node_ids)  # 返回所有被删除的节点ID
            })

    except StrategySituation.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': '节点不存在'
        })
    except Exception as e:
        print(f"Error deleting situation: {str(e)}")
        # 获取详细的错误信息和堆栈跟踪
        import traceback
        error_details = traceback.format_exc()
        print(f"Error details: {error_details}")
        
        return JsonResponse({
            'success': False,
            'message': f'删除失败: {str(e)}'
        })

def DeleteSituationGroup(request):
    try:
        data = request.POST
        root_node_id = data['root_node_id']
        strategy_id = data['strategy_id']

        def get_all_child_ids(node_id, collected_ids=None):
            if collected_ids is None:
                collected_ids = set()
            # 获取直接子节点
            children = StrategySituation.objects.filter(parents_ID=node_id)
            for child in children:
                collected_ids.add(child.ID)
                # 递归获取子节点的子节点
                get_all_child_ids(child.ID, collected_ids)
            return collected_ids
        
        # 开始数据库事务
        with transaction.atomic():
            # 1. 获取所有需要删除的节点ID
            all_node_ids = get_all_child_ids(root_node_id)
            # 添加根节点ID
            all_node_ids.add(int(root_node_id))

            # 2. 删除情势组记录
            StrategySituationGroup.objects.filter(ID=root_node_id,strategy_ID=strategy_id).delete()
            # 3. 删除所有相关节点
            StrategySituation.objects.filter(ID__in=all_node_ids).delete()
        return HttpResponse(200)
    
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

@csrf_exempt
def SaveSituationNode(request):
    try:
        data = request.POST
        strategy_id = data['strategy_id']
        parent_id = data['parent_id']
        print(strategy_id,parent_id,'parent_id')
        situation_type = data['situation_type']
        situation_content = data['situation_content']
        is_root = data['is_root']

        ssinfo = StrategySituation.objects.create(
            strategy_ID=strategy_id,
            situation_is_root=is_root,
            parents_ID=parent_id,
            situation_type=situation_type,
            situation_content=situation_content,
        )
        new_id = ssinfo.ID  # 或者使用 ssinfo.pk

        if is_root == 'True':
            StrategySituationGroup.objects.create(
                ID=new_id,
                strategy_ID=strategy_id,
                situation_group_title=situation_content,
            )

        data = {
            'new_id' : new_id,
        }

        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
    
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def UpdateSituationGroup(request):
    try:
        data = request.POST
        root_node_id = data['root_node_id']
        title = data['title']
        StrategySituationGroup.objects.filter(ID=root_node_id).update(situation_group_title=title)
        return HttpResponse(201)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def ChangeNodeType(request):
    try:
        data = request.POST
        
        node_id = data['nodeId']
        new_type = data['newType']
        StrategySituation.objects.filter(ID=node_id).update(situation_type=new_type)
        return HttpResponse(201)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def UpdateSituationContent(request):
    try:
        data = request.POST
        node_id = data['nodeId']
        content = data['content']
        StrategySituation.objects.filter(ID=node_id).update(situation_content=content)
        return HttpResponse(201)
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)



def generate_llm_response(prompt):
    """生成 LLM 响应的生成器函数"""
    try:
        # Ollama API 调用
        response = requests.post(
            'http://localhost:11434/api/generate',
            json={
                'model': 'qwen2.5:32b',
                'prompt': prompt,
                'stream': True
            },
            stream=True
        )
        
        for line in response.iter_lines():
            if line:
                json_response = json.loads(line)
                if 'response' in json_response:
                    yield json_response['response']
                
                # 如果是最后一条消息，结束流式响应
                if json_response.get('done', False):
                    break
                    
    except Exception as e:
        yield f"Error: {str(e)}"



def CreateStrategy(request):
    try:
        data = request.POST
        str_name = data['str_name']
        str_case_tips = data['str_case_tips']
        cons_id = data['cons_id']

        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS = req['ID']
        create_time_stamp = req['create_time_stamp']
        # 把时间戳换成时间
        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
        # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
        token_str = str(IDS) + str(create_time_stamp)
        cons_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
        # ------------------------------------------

        # 创建策略
        Strategy.objects.create(
            ID=IDS,
            cons_id=cons_id,
            strategy_name=str_name,
            strategy_token=cons_token,
            strategy_case_tips=str_case_tips,
            strategy_status='effective',
            strategy_score=0,
            strategy_substr_num=0,
            strategy_info_integrity=0,
            create_time=create_time,
        )

        data = {
            'strategy_id' : IDS,
            'create_time' : create_time,
            'strategy_score' : 0,
            'strategy_substr_num' : 0,
            'strategy_info_integrity' : 0,
        }

        return HttpResponse(json.dumps(data,cls=ComplexEncoder))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def SimulationView(request,cons_id):
    try:
        strData = Strategy.objects.filter(cons_id=cons_id).values()
        strData = list(strData)[0]

        return render(request, 'simulation.html', {'strData':strData})

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def RealTimeView(request,cons_id):
    try:
        strData = Strategy.objects.filter(cons_id=cons_id).values()
        strData = list(strData)[0]

        return render(request, 'realtimeinfo.html', {'strData':strData})

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)


def KnowLedgeView(request,cons_id):
    try:
        strData = Strategy.objects.filter(cons_id=cons_id).values()
        strData = list(strData)[0]

        return render(request, 'knowledgeware.html', {'strData':strData})

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def GetKnowledgepages(request):
    try:
        def build_page_tree(parent_id=None):
            # 如果是根级页面，parent_pageID应该为0或None
            if parent_id is None:
                pages = KnowledgePage.objects.filter(parent_pageID__isnull=True) | KnowledgePage.objects.filter(parent_pageID=0)
            else:
                pages = KnowledgePage.objects.filter(parent_pageID=parent_id)
            
            pages = pages.order_by('create_time')
            result = []
            
            for page in pages:
                # 构建页面数据
                page_data = {
                    'id': page.ID,
                    'title': page.page_title,
                    'count': page.page_kn_count,
                    'parent_id': page.parent_pageID if page.parent_pageID else 0,
                    'create_time': page.create_time.strftime('%Y-%m-%d %H:%M:%S'),
                    'last_modified': page.last_modified.strftime('%Y-%m-%d %H:%M:%S'),
                }
                
                # 递归获取子页面
                children = build_page_tree(page.ID)
                if children:
                    page_data['children'] = children
                
                result.append(page_data)
            print(result,'result')
            return result

        # 获取根级页面及其所有子页面
        pages = build_page_tree(None)
        
        return JsonResponse({
            'status': 'success',
            'data': pages
        })
        
    except Exception as e:
        print(f"Error in GetKnowledgepages: {str(e)}")  # 添加日志
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def GetKnowledgePageContent(request, page_id):
    """获取具体页面内容"""
    try:
        # 获取指定页面
        page = get_object_or_404(KnowledgePage, ID=page_id)
        
        # 构建返回数据
        page_data = {
            'id': page.ID,
            'title': page.page_title,
            'content': page.page_content,
            'parent_id': page.parent_pageID,
            'count': page.page_kn_count,
            'create_time': page.create_time.strftime('%Y-%m-%d %H:%M:%S'),
            'last_modified': page.last_modified.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        return JsonResponse({
            'status': 'success',
            'data': page_data
        })
        
    except KnowledgePage.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': '页面不存在'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def CreateKnowledgepage(request):
    """创建知识页面"""
    try:
        data = json.loads(request.body)
        title = data.get('title')
        parent_id = data.get('parent_id', 0)
        
        if not title:
            return JsonResponse({
                'status': 'error',
                'message': '页面标题不能为空'
            }, status=400)
        
        new_page = KnowledgePage.objects.create(
            page_title=title,
            parent_pageID=parent_id,
            page_kn_count=0
        )
        
        return JsonResponse({
            'status': 'success',
            'data': {
                'id': new_page.ID,
                'title': new_page.page_title,
                'count': new_page.page_kn_count,
                'parent_id': new_page.parent_pageID,
                'create_time': new_page.create_time.strftime('%Y-%m-%d %H:%M:%S'),
                'last_modified': new_page.last_modified.strftime('%Y-%m-%d %H:%M:%S')
            }
        })
        
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=500)
    
@csrf_exempt
@require_http_methods(["PUT"])
def UpdateKnowledgepage(request, page_id):
    try:
        # 获取要更新的页面
        page = KnowledgePage.objects.get(ID=page_id)
        
        # 解析请求数据
        data = json.loads(request.body)
        
        # 更新字段
        if 'title' in data:
            page.page_title = data['title']
        if 'content' in data:
            page.page_content = data['content']
        # if 'count' in data:
        #     page.page_kn_count = data['count']
            
        # 自动更新修改时间
        page.last_modified = timezone.now()
        page.save()
        
        # 构建返回数据
        page_data = {
            'id': page.ID,
            'title': page.page_title,
            'content': page.page_content,  # 添加 content 字段
            'count': page.page_kn_count,
            'create_time': page.create_time.strftime('%Y-%m-%d %H:%M:%S'),
            'last_modified': page.last_modified.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        return JsonResponse({
            'status': 'success',
            'message': '页面更新成功',
            'data': page_data
        })
        
    except KnowledgePage.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': '页面不存在'
        }, status=404)
        
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'更新页面失败: {str(e)}'
        }, status=500)

@csrf_exempt
@require_http_methods(["DELETE"])
def DeleteKnowledgepage(request, page_id):
    try:
        # 获取要删除的页面及其所有子页面
        def get_child_pages(parent_id):
            children = KnowledgePage.objects.filter(parent_pageID=parent_id)
            for child in children:
                yield child
                yield from get_child_pages(child.ID)

        # 获取主页面
        page = get_object_or_404(KnowledgePage, ID=page_id)
        
        # 收集所有要删除的页面ID
        pages_to_delete = [page]
        pages_to_delete.extend(get_child_pages(page_id))
        
        # 删除所有相关页面
        for p in pages_to_delete:
            p.delete()
        
        return JsonResponse({
            'status': 'success',
            'message': '页面已删除'
        })
        
    except KnowledgePage.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': '页面不存在'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=500)

# 文件存储配置
UPLOAD_ROOT = os.path.join(settings.MEDIA_ROOT, 'uploads')
FILE_INFO_PATH = os.path.join(UPLOAD_ROOT, 'file_info.json')
CATEGORIES_PATH = os.path.join(UPLOAD_ROOT, 'categories.json')
ALLOWED_EXTENSIONS = {
    # 文档类型
    'doc', 'docx', 'pdf', 'txt', 'rtf', 'odt',
    # 表格类型
    'xls', 'xlsx', 'csv',
    # 数据类型
    'json', 'xml',
    # 图片类型
    'jpg', 'jpeg', 'png', 'gif', 'bmp',
    # 压缩文件
    'zip', 'rar', '7z',
    # 其他类型
    'ppt', 'pptx'
}

def GetCategories(request):
    try:
        categories = FileCategory.objects.all().order_by('-create_time')
        return JsonResponse({
            'categories': [{
                'id': category.ID,
                'name': category.dir_name,
                'description': category.dir_describe,
                'file_count': category.dir_file_count,
                'create_time': category.create_time.strftime('%Y-%m-%d %H:%M:%S')
            } for category in categories]
        })
    except Exception as e:
        print(e)
        return JsonResponse({'error': str(e)}, status=500)
    
def GetCategory(request, category_id):
    try:
        category = FileCategory.objects.get(id=category_id)
        return JsonResponse({
            'id': category.ID,
            'name': category.dir_name,
            'description': category.dir_describe,
            'file_count': category.dir_file_count,
            'create_time': category.create_time.strftime('%Y-%m-%d %H:%M:%S')
        })
    except FileCategory.DoesNotExist:
        return JsonResponse({'error': '类别不存在'}, status=404)
    except Exception as e:
        print(e)
        return JsonResponse({'error': str(e)}, status=500)
    

def CreateCategory(request):
    """创建数据类别"""
    try:
        data = request.POST
        nameInput = data['name']
        descInput = data['description']

        # 生成类别目录
        category_id = str(uuid.uuid4())
        category_path = os.path.join(UPLOAD_ROOT, category_id)
        os.makedirs(category_path, exist_ok=True)

        # 保存到数据库
        category = FileCategory.objects.create(
            ID=category_id,
            dir_name=nameInput,
            dir_describe=descInput,
            dir_path=category_path,
            dir_file_count=0
        )

        response_data = {
            'category_id': category.ID,
        }

        return HttpResponse(json.dumps(response_data, cls=ComplexEncoder))

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        return HttpResponse(json.dumps({'error': str(e)}), status=500)

def DeleteCategory(request):
    """删除类别"""
    try:
        if request.method != 'DELETE':
            return HttpResponse(json.dumps({
                'code': 400,
                'error': '无效的请求方法'
            }))

        # 从 QueryDict 中获取数据
        # DELETE 请求的数据在 request.body 中
        try:
            # 解析 URL 编码的数据
            from urllib.parse import parse_qs
            body_unicode = request.body.decode('utf-8')
            body_data = parse_qs(body_unicode)
            category_id = body_data.get('category_id', [None])[0]
        except Exception as e:
            return HttpResponse(json.dumps({
                'code': 400,
                'error': '无效的请求数据'
            }))

        if not category_id:
            return HttpResponse(json.dumps({
                'code': 400,
                'error': '未提供类别ID'
            }))

        try:
            # 获取类别
            category = FileCategory.objects.get(ID=category_id)
            
            # 删除类别下的所有文件
            FileInfo.objects.filter(categoryID=category).delete()
            
            # 删除类别
            category.delete()

            return HttpResponse(json.dumps({
                'code': 200,
                'message': '类别删除成功'
            }))

        except FileCategory.DoesNotExist:
            return HttpResponse(json.dumps({
                'code': 404,
                'error': '类别不存在'
            }))

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        return HttpResponse(json.dumps({
            'code': 500,
            'error': str(e)
        }))

def EditCategory(request):
    """编辑类别"""
    data = request.POST
    new_name = data['new_name']
    category_id = data['category_id']
    FileCategory.objects.filter(ID=category_id).update(dir_name=new_name)
    return HttpResponse(200)

def UploadFile(request):
    """上传文件"""
    try:
        if request.method != 'POST':
            return HttpResponse(json.dumps({
                'code': 400,
                'error': '无效的请求方法'
            }))

        # 获取文件和类别ID
        file = request.FILES.get('file')
        category_id = request.POST.get('category_id')

        if not file:
            return HttpResponse(json.dumps({
                'code': 400,
                'error': '未提供文件'
            }))

        if not category_id:
            return HttpResponse(json.dumps({
                'code': 400,
                'error': '未提供类别ID'
            }))

        # 检查文件类型
        file_extension = file.name.split('.')[-1].lower()
        if file_extension not in ALLOWED_EXTENSIONS:
            return HttpResponse(json.dumps({
                'code': 400,
                'error': f'不支持的文件类型: {file_extension}'
            }))

        try:
            category = FileCategory.objects.get(ID=category_id)
        except FileCategory.DoesNotExist:
            return HttpResponse(json.dumps({
                'code': 404,
                'error': '类别不存在'
            }))

        # 创建类别目录
        category_path = os.path.join(UPLOAD_ROOT, str(category_id))
        os.makedirs(category_path, exist_ok=True)

        # 在类别目录下保存文件
        file_path = os.path.join(category_path, file.name)

        # 如果文件已存在，添加序号
        base_name, extension = os.path.splitext(file.name)
        counter = 1
        while os.path.exists(file_path):
            new_name = f"{base_name}({counter}){extension}"
            file_path = os.path.join(category_path, new_name)
            counter += 1

        # 保存文件
        with open(file_path, 'wb+') as destination:
            for chunk in file.chunks():
                destination.write(chunk)

        # 创建文件记录
        new_file = FileInfo.objects.create(
            categoryID=category,
            file_name=os.path.basename(file_path),  # 使用可能修改后的文件名
            file_type=file_extension.upper(),
            file_size=file.size,
            file_path=os.path.join(str(category_id), os.path.basename(file_path))  # 存储相对路径，包含类别目录
        )

        # 更新类别的文件数量
        category.dir_file_count = FileInfo.objects.filter(categoryID=category).count()
        category.save()

        return HttpResponse(json.dumps({
            'code': 200,
            'message': '上传成功',
            'data': {
                'file_id': str(new_file.ID),
                'file_name': new_file.file_name,
                'file_path': new_file.file_path
            }
        }))

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        return HttpResponse(json.dumps({
            'code': 500,
            'error': str(e)
        }))
    
# 文件名安全处理函数
def secure_filename(filename):
    """确保文件名安全"""
    # 移除路径分隔符
    filename = os.path.basename(filename)
    # 移除不安全字符
    filename = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
    return filename
    
def GetFiles(request):
    """获取文件列表"""
    try:
        print(request.GET,'request.GET')
        category_id = request.GET.get('category_id')
        keyword = request.GET.get('keyword', '').strip()  # 获取搜索关键词
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 10))

        # 获取指定类别的文件
        files = FileInfo.objects.filter(categoryID=category_id)
        
        # 如果有搜索关键词，进行文件名过滤
        if keyword:
            # 使用 icontains 进行不区分大小写的模糊搜索
            files = files.filter(file_name__icontains=keyword)

            print(keyword,files,'搜索')
        
        # 计算分页
        start = (page - 1) * page_size
        end = start + page_size
        
        # 获取分页数据
        files_page = files[start:end]
        
        # 构造返回数据
        files_data = []
        for file in files_page:
            files_data.append({
                'id': str(file.ID),
                'name': file.file_name,
                'type': file.file_type,
                'size': file.file_size,
                'source': file.file_path,
                'update_time': file.update_time.strftime('%Y-%m-%d %H:%M')
            })

        return HttpResponse(json.dumps({
            'code': 200,
            'data': {
                'files': files_data,
                'total': files.count(),
                'page': page,
                'page_size': page_size,
                'keyword': keyword  # 返回搜索关键词，方便前端处理
            }
        }))
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        return HttpResponse(json.dumps({
            'code': 500,
            'error': str(e)
        }))

def DownloadFile(request):
    """下载文件"""
    try:
        file_id = request.GET.get('file_id')
        if not file_id:
            return HttpResponse(json.dumps({
                'code': 400,
                'error': '未提供文件ID'
            }))

        try:
            # 获取文件信息
            file_info = FileInfo.objects.get(ID=file_id)
        except FileInfo.DoesNotExist:
            return HttpResponse(json.dumps({
                'code': 404,
                'error': '文件不存在'
            }))

        # 构建完整的文件路径
        file_path = os.path.join(UPLOAD_ROOT, str(file_info.categoryID.ID), file_info.file_name)
        
        # 检查文件是否存在
        if not os.path.exists(file_path):
            return HttpResponse(json.dumps({
                'code': 404,
                'error': '文件不存在或已被删除'
            }))

        # 读取文件
        try:
            with open(file_path, 'rb') as f:
                response = HttpResponse(f.read())
                response['Content-Type'] = 'application/octet-stream'
                response['Content-Disposition'] = f'attachment; filename*=UTF-8\'\'{quote(file_info.file_name)}'
                return response
        except Exception as e:
            print('文件读取错误:', e)
            return HttpResponse(json.dumps({
                'code': 500,
                'error': '文件读取失败'
            }))

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        return HttpResponse(json.dumps({
            'code': 500,
            'error': str(e)
        }))

def DeleteFile(request):
    """删除文件"""
    try:
        if request.method != 'DELETE':
            return HttpResponse(json.dumps({
                'code': 400,
                'error': '无效的请求方法'
            }))

        # 从 DELETE 请求中获取数据
        try:
            from urllib.parse import parse_qs
            body_unicode = request.body.decode('utf-8')
            body_data = parse_qs(body_unicode)
            file_id = body_data.get('file_id', [None])[0]
        except Exception as e:
            print("解析请求数据失败:", e)
            return HttpResponse(json.dumps({
                'code': 400,
                'error': '无效的请求数据'
            }))

        if not file_id:
            return HttpResponse(json.dumps({
                'code': 400,
                'error': '未提供文件ID'
            }))

        try:
            # 获取文件信息
            file_info = FileInfo.objects.get(ID=file_id)
            category = file_info.categoryID

            # 构建完整的文件路径
            file_path = os.path.join(UPLOAD_ROOT, str(category.ID), file_info.file_name)

            # 删除物理文件
            if os.path.exists(file_path):
                os.remove(file_path)

            # 删除数据库记录
            file_info.delete()

            # 更新类别的文件数量
            new_count = FileInfo.objects.filter(categoryID=category).count()
            category.dir_file_count = new_count
            category.save()

            return HttpResponse(json.dumps({
                'code': 200,
                'message': '文件删除成功',
                'data': {
                    'file_count': new_count  # 返回更新后的文件数量
                }
            }))

        except FileInfo.DoesNotExist:
            return HttpResponse(json.dumps({
                'code': 404,
                'error': '文件不存在'
            }))
        except Exception as e:
            print('文件删除错误:', e)
            return HttpResponse(json.dumps({
                'code': 500,
                'error': '文件删除失败'
            }))

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)
        return HttpResponse(json.dumps({
            'code': 500,
            'error': str(e)
        }))
    

def GetStrategySets(request):
    """
    获取所有策略集的基本信息
    返回格式：
    {
        "code": 200,
        "message": "success",
        "strategy_sets": [
            {
                "id": 1,
                "name": "策略集名称",
                "root_situation_name": "根节点内容",
                "status": "active",
                "update_time": "2024-03-21 10:00:00"
            },
            ...
        ]
    }
    """
    try:
        # 获取所有活跃的策略集
        strategies = list(Strategy.objects.filter(
            strategy_status='effective'
        ).order_by('-update_time').values())
        print(strategies,'strategies')
        return JsonResponse({
            "code": 200,
            "message": "success",
            "strategy_sets": strategies
        })

    except Exception as e:
        print(f"Error in GetStrategySets: {str(e)}")
        print('行号', e.__traceback__.tb_lineno)


def GetStrategySituations(request):
    """获取指定策略集下的所有情势节点"""
    try:
        strategy_set_id = request.GET.get('strategy_set_id')
        
        # 严格的参数验证
        if not strategy_set_id:
            return JsonResponse({
                "code": 400,
                "message": "缺少策略集ID参数",
                "situations": []
            })
            
        # 确保 strategy_set_id 是有效的整数
        try:
            strategy_set_id = int(strategy_set_id)
        except (TypeError, ValueError):
            return JsonResponse({
                "code": 400,
                "message": "无效的策略集ID格式",
                "situations": []
            })

        # 验证策略集是否存在
        try:
            strategy = Strategy.objects.get(ID=strategy_set_id)
        except Strategy.DoesNotExist:
            return JsonResponse({
                "code": 404,
                "message": "未找到该策略集",
                "situations": []
            })

        # 获取该策略集下的所有情势节点
        situations = StrategySituation.objects.filter(
            strategy_ID=strategy_set_id,
            situation_is_root=True
        ).order_by('create_time')

        # 转换为前端需要的格式
        situation_list = []
        for situation in situations:
            situation_data = {
                "id": situation.ID,
                "name": situation.situation_content,
                "type": situation.situation_type,
                "parent_id": situation.parents_ID,
                "is_root": situation.situation_is_root
            }
            situation_list.append(situation_data)

        return JsonResponse({
            "code": 200,
            "message": "success",
            "situations": situation_list
        })

    except Exception as e:
        print(f"Error in GetStrategySituations: {str(e)}")
        return JsonResponse({
            "code": 500,
            "message": f"系统错误: {str(e)}",
            "situations": []
        })


@csrf_exempt
def GetStrategyNode(request, node_id):
    """获取单个策略节点的详细信息"""
    try:
        # 验证节点ID
        try:
            node_id = int(node_id)
        except (TypeError, ValueError):
            return JsonResponse({
                "code": 400,
                "message": "无效的节点ID格式",
                "data": None
            })

        # 获取节点信息
        try:
            node = StrategySituation.objects.get(ID=node_id)
        except StrategySituation.DoesNotExist:
            return JsonResponse({
                "code": 404,
                "message": "未找到该节点",
                "data": None
            })

        # 获取节点关联的所有文件
        files = StrategySituationFile.objects.filter(situation=node).order_by('-create_time')
        files_data = [{
            'file_id': str(file.file_id),
            'file_name': file.file_name,
            'file_url': file.file_url,
            'create_time': file.create_time.strftime('%Y-%m-%d %H:%M:%S')
        } for file in files]

        # 获取节点关联的所有知识页面
        knowledge_pages = StrategySituationKnowledge.objects.filter(situation=node).order_by('-create_time')
        knowledge_data = [{
            'id': page.page_id,
            'title': page.page_title,
            'create_time': page.create_time.strftime('%Y-%m-%d %H:%M:%S')
        } for page in knowledge_pages]

        # 构建节点详细信息
        node_data = {
            "id": node.ID,
            "strategy_ID": node.strategy_ID,
            "situation_is_root": node.situation_is_root,
            "parents_ID": node.parents_ID,
            "situation_type": node.situation_type,
            "situation_content": node.situation_content,
            "situation_details": node.situation_details,
            "realtime_data": {
                "files": files_data,
                "total_count": len(files_data)
            },
            "knowledge": {
                "pages": knowledge_data,  # 改为返回页面数组
                "total_count": len(knowledge_data)
            },
            "create_time": node.create_time.strftime('%Y-%m-%d %H:%M:%S'),
            "update_time": node.update_time.strftime('%Y-%m-%d %H:%M:%S')
        }

        return JsonResponse({
            "code": 200,
            "message": "success",
            "data": node_data
        }, encoder=ComplexEncoder)

    except Exception as e:
        print(f"Error in GetStrategyNode: {str(e)}")
        # 获取详细的错误信息和堆栈跟踪
        import traceback
        error_details = traceback.format_exc()
        print(f"Error details: {error_details}")
        
        return JsonResponse({
            "code": 500,
            "message": f"系统错误: {str(e)}",
            "data": None
        })

@require_http_methods(["POST"])
@csrf_exempt
def SaveStrategyNode(request):
    try:
        # 获取节点ID
        node_id = request.POST.get('node_id')
        if not node_id:
            return JsonResponse({
                'code': 400,
                'message': '节点ID不能为空'
            })

        # 获取或创建节点
        node = StrategySituation.objects.filter(ID=node_id).first()
        if not node:
            return JsonResponse({
                'code': 404,
                'message': '节点不存在'
            })

        # 更新基本信息
        node.situation_content = request.POST.get('situation_content', node.situation_content)
        node.situation_details = request.POST.get('situation_details', node.situation_details)
        node.situation_type = request.POST.get('situation_type', node.situation_type)

        # 处理实时数据文件
        selected_files = request.POST.get('selected_files')
        if selected_files:
            try:
                files = json.loads(selected_files)
                if isinstance(files, list) and files:
                    # 清除旧的文件关联
                    StrategySituationFile.objects.filter(situation=node).delete()
                    
                    # 创建新的文件关联
                    for file_id in files:
                        file_info = FileInfo.objects.filter(ID=file_id).first()
                        if file_info:
                            StrategySituationFile.objects.create(
                                situation=node,
                                file_id=uuid.UUID(file_id),
                                file_name=file_info.file_name,
                                file_url=file_info.file_path
                            )
            except json.JSONDecodeError:
                return JsonResponse({
                    'code': 400,
                    'message': '文件数据格式错误'
                })

        # 处理知识条目
        knowledge_items = request.POST.get('knowledge_items')
        if knowledge_items:
            try:
                items = json.loads(knowledge_items)
                if isinstance(items, list):
                    # 清除旧的知识页面关联
                    StrategySituationKnowledge.objects.filter(situation=node).delete()
                    
                    # 创建新的知识页面关联
                    for item in items:
                        StrategySituationKnowledge.objects.create(
                            situation=node,
                            page_id=item.get('id'),
                            page_title=item.get('title', '')
                        )
            except json.JSONDecodeError:
                return JsonResponse({
                    'code': 400,
                    'message': '知识数据格式错误'
                })

        # 保存更改
        node.save()

        # 返回数据时包含所有关联文件和知识页面
        files_data = [{
            'id': str(f.file_id),
            'name': f.file_name,
            'url': f.file_url
        } for f in node.files.all()]

        knowledge_data = [{
            'id': k.page_id,
            'title': k.page_title
        } for k in node.knowledge_pages.all()]

        return JsonResponse({
            'code': 200,
            'message': '保存成功',
            'data': {
                'id': node.ID,
                'content': node.situation_content,
                'type': node.situation_type,
                'details': node.situation_details,
                'realtime_data': {
                    'files': files_data
                },
                'knowledge': {
                    'pages': knowledge_data
                },
                'update_time': node.update_time.strftime('%Y-%m-%d %H:%M:%S')
            }
        })

    except Exception as e:
        print(f"Error in SaveStrategyNode: {str(e)}")
        print('行号', e.__traceback__.tb_lineno)
        return JsonResponse({
            'code': 500,
            'message': f'保存失败: {str(e)}'
        })

@csrf_exempt
@require_http_methods(["GET"])
def GetNodeFileInfo(request, node_id):
    try:
        node = StrategySituation.objects.get(ID=node_id)
        
        # 获取节点关联的所有文件
        files = StrategySituationFile.objects.filter(situation=node).order_by('-create_time')
        
        files_data = [{
            'file_id': str(file.file_id),
            'file_name': file.file_name,
            'file_url': file.file_url,
            'create_time': file.create_time.strftime('%Y-%m-%d %H:%M:%S')
        } for file in files]
        
        response_data = {
            'code': 200,
            'message': 'success',
            'data': {
                'files': files_data,
                'total_count': len(files_data)
            }
        }
        
        return JsonResponse(response_data)
    
    except StrategySituation.DoesNotExist:
        return JsonResponse({
            'code': 404,
            'message': '节点不存在'
        })
    except Exception as e:
        print(f"Error in GetNodeFileInfo: {str(e)}")
        print('行号', e.__traceback__.tb_lineno)
        return JsonResponse({
            'code': 500,
            'message': f'获取文件信息失败: {str(e)}'
        })


# 提案流程全部修改，所有原合约都不具备执行能力，暂时停用功能
@csrf_exempt
def FreedomMachine_R(request):
    try:
        return
        # 立即执行则直接调用，延期执行则放置列表，每次触发时遍历
        data = request.POST
        #==========处理格式
        for i in data:
            info = i
        info = json.loads(info)
        #==========
        if info['oper'] == 'aggr':
            agreedata = AgreementOffice.objects.filter(ID=info['aggr_ID']).values()
            # 因为这里拿到的query有时候是列表嵌套字典，这时候先 [0]访问到的就是字典了
            agreedata = list(agreedata)[0]
            agreeID = agreedata['ID']
            trigger = agreedata['trigger']
            target = agreedata['target']
            
            happen = agreedata['happen'] #假设事件描述
            execute = agreedata['execute']
            duty_dpm_ID = int(agreedata['duty_dpm_ID'])
            executeinfo = agreedata['executeinfo']
            executeinfo2 = agreedata['executeinfo2']
            executeinfo3 = agreedata['executeinfo3']
            silence = agreedata['silence']
            constitution_name = agreedata['constitution_name']
            constitution_ID = agreedata['constitution_ID']
            agreement_token = agreedata['agreement_token']
            
            print('发生了什么')
            # 把其他参数在这里获取，就可以同样流程了
            if trigger == 'Milestone':
                print('发生了什么nani')
                # 里程碑，判断是否执行状态是等待执行,否则不执行
                EXlist = Ex_Milestone.objects.filter(aggr_ID=agreeID).values()
                EXlist = list(EXlist)[0]
                EXID = EXlist['ID']
                if EXlist['ex_status'] == 'waiting':
                    print('wt')
                    task_info = {
                        'taskname': executeinfo,\
                        'task_describe': happen,\
                        'duty_dpm': duty_dpm_ID,\
                        'expect_date': executeinfo2,\
                        'price': executeinfo3,\
                        'cons_id': constitution_ID
                    }
                    print('创建ex')
                if execute == 'creativeTask':
                    print('jinru')
                    headers = {"content-type":"application/x-www-form-urlencoded"}
                    url = 'http://127.0.0.1:8111/CreativeBroker/TaskCreate/'
                    req = requests.post(url,json=task_info,headers=headers)
                    # 修改EX状态
                    Ex_Milestone.objects.filter(ID=EXID).update(ex_status='finish')     
                    print('creativeTask')
                    return HttpResponse(201)

                elif execute == 'SettleTask':
                    # 暂时没想到需要触发割接的场景
                    pass
                elif execute == 'DiscordTask':
                    # 触发关闭任务，也没想到有什么场景，先留着
                    pass        
                return HttpResponse(201)

            elif trigger == 'Adjudication':
                print('进入裁决')
                # exnow 表示立即执行
                if target == 'exnow':
                    print('立即执行')
                    # shanchu1tian1
                    if execute == 'Termination':
                        print('终结')
                        op_result = ConstitutionOffice.objects.filter(ID=constitution_ID).update(constitution_status='Termination')
                        op_result = ConstitutionValue_PM.objects.filter(ID=constitution_ID).update(constitution_status='Termination')
                        #op_result = ConstitutionValue_Record_PM.objects.filter(constitution_token=constitution_token).update(constitution_status='Termination')
                        return HttpResponse(201)
    except Exception as e:
        print('行号', e.__traceback__.tb_lineno)
        print(e)


# 高级协议调度器
@csrf_exempt
def AdvanceAgree_Scheduler_Center(request):
    aainfo = AdvAgree.objects.filter(agree_register_status='register').values()
    for i in list(aainfo):
        agvagreename = i['agree_name']
        advagree = globals().get(agvagreename)
        if callable(advagree):
            advagree()


    # Endless()
    # Savior()
    # Ascender()
    # Eliminations()

# 高级协议
def Endless():
    rongeinfo = DailyPerformance_Basic.objects.all().values()
    rongeinfo = list(rongeinfo)[-1]
    expect_now = rongeinfo['expect']

    advinfo = AdvAgree.objects.filter(agree_name='Endless').values()
    advinfo = list(advinfo)[0]

    if expect_now == 0 and advinfo['agree_status'] == 'pending':
        AdvAgree.objects.filter(agree_name='Endless').update(
            agree_status = 'trigger'
        )
        
        # 添加触发记录
        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS = req['ID']
        create_time_stamp = req['create_time_stamp']
        # 把时间戳换成时间
        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
        # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
        token_str = str(IDS) + str(create_time_stamp)
        record_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()

        trigger_content = create_time.strftime("%Y-%m-%d %H:%M:%S") + ' [Endless 已触发]'

        # ------------------------------------------
        AdvAgree_TriggerRecord.objects.create(
            ID = IDS,\
            agree_name = 'Endless',\
            trigger_content = trigger_content,\
            create_time = create_time,\
        )

        print(trigger_content) 

        # 派发绝境协议券
        offinfo = FoundationOffering.objects.filter(Offering_Name='绝境协议').values()
        offinfo = list(offinfo)[0]
        offID = offinfo['ID']
        offName = offinfo['Offering_Name']
        OffValue = offinfo['Offering_Value']
        ofFoundation = offinfo['ofFoundation']
        Offering_Status = offinfo['Offering_Status']
        
        Offering_Allocation = offinfo['Offering_Allocation']

        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS = req['ID']
        create_time_stamp = req['create_time_stamp']
        # 把时间戳换成时间
        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
        token_str = str(IDS) + str(create_time_stamp)
        tk_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
        # ------------------------------------------

        UserHaveTicket.objects.create(
            TicketID = IDS,\
            Ticket_Token = tk_token,\
            OfferingID = offID,\
            Offering_Name = offName,\
            Offering_Value = OffValue,\
            ofFoundation = ofFoundation,\
            Offering_Status = Offering_Status,\
            Have_Status = 'open',\
            create_time = create_time,\
        )

        Offering_Allocation += 1
        FoundationOffering.objects.filter(ID=offID).update(Offering_Allocation=Offering_Allocation)


        # savior 进入准备阶段
        AdvAgree.objects.filter(agree_name='Savior').update(
            agree_status = 'ready'
        )
        # 加入协议内容的部分后续更新

    # endless 只持续7天，7天后失效
    if advinfo['agree_status'] == 'trigger':
        now = datetime.datetime.now()
        seven_days_ago = now - datetime.timedelta(days=7)
        if seven_days_ago <= advinfo['create_time'] <= now:
            AdvAgree.objects.filter(agree_name='Endless').update(
                agree_status = 'pending'
            )
            trigger_content = now.strftime("%Y-%m-%d %H:%M:%S") + ' [Endless 失效]'
            # 找ID服务器获取ID---------------------------
            headers = {"content-type":"application/x-www-form-urlencoded"}
            url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
            req = requests.post(url,headers=headers)
            # 用这个方式获取内容
            req = json.loads(req.text)
            IDS = req['ID']
            create_time_stamp = req['create_time_stamp']
            # 把时间戳换成时间
            create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
            # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
            token_str = str(IDS) + str(create_time_stamp)
            record_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()

            trigger_content = create_time.strftime("%Y-%m-%d %H:%M:%S") + ' [Endless 已失效]'
            # ------------------------------------------
            AdvAgree_TriggerRecord.objects.create(
                ID = IDS,\
                agree_name = 'Endless',\
                trigger_content = trigger_content,\
                create_time = create_time,\
            )

    else:
        pass
    

def Savior():
    # 当 savior 状态是 ready，开始查询Endless的调用记录，并在7天内持续观察情绪到达 1000，则绝境停止，Savior触发
    agreeinfo = AdvAgree.objects.filter(agree_name='Savior').values()
    agreeinfo = list(agreeinfo)[0]
    if agreeinfo['agree_status'] == 'ready':

        endlees_record = AdvAgree_TriggerRecord.objects.filter(agree_name='Endless').values()
        last_record = list(endlees_record)[-1]
        record_time = last_record['create_time']

        now = datetime.datetime.now()
        seven_days_ago = now - datetime.timedelta(days=7)

        if seven_days_ago <= record_time <= now:
            rongeinfo = DailyPerformance_Basic.objects.all().values()
            rongeinfo = list(rongeinfo)[-1]
            expect_now = rongeinfo['expect']
            if expect_now >= 1000:
                # 触发 Savior
                AdvAgree.objects.filter(agree_name='Savior').update(
                    agree_status = 'trigger'
                )
                AdvAgree.objects.filter(agree_name='Endless').update(
                    agree_status = 'pending'
                )
                AdvAgree.objects.filter(agree_name='Ascender').update(
                    agree_status = 'ready'
                )
                # 找ID服务器获取ID---------------------------
                headers = {"content-type":"application/x-www-form-urlencoded"}
                url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
                req = requests.post(url,headers=headers)
                # 用这个方式获取内容
                req = json.loads(req.text)
                IDS = req['ID']
                create_time_stamp = req['create_time_stamp']
                # 把时间戳换成时间
                create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
                # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
                token_str = str(IDS) + str(create_time_stamp)
                record_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()

                trigger_content = create_time.strftime("%Y-%m-%d %H:%M:%S") + ' [Savior 已触发]'
                # ------------------------------------------
                AdvAgree_TriggerRecord.objects.create(
                    ID = IDS,\
                    agree_name = 'Endless',\
                    trigger_content = trigger_content,\
                    create_time = create_time,\
                )

                print(trigger_content)
    # 仅7天有效
    if seven_days_ago <= agreeinfo['create_time'] <= now:
        AdvAgree.objects.filter(agree_name='Savior').update(
            agree_status = 'pending'
        )
        # 找ID服务器获取ID---------------------------
        headers = {"content-type":"application/x-www-form-urlencoded"}
        url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
        req = requests.post(url,headers=headers)
        # 用这个方式获取内容
        req = json.loads(req.text)
        IDS = req['ID']
        create_time_stamp = req['create_time_stamp']
        # 把时间戳换成时间
        create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
        # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
        token_str = str(IDS) + str(create_time_stamp)
        record_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()

        trigger_content = create_time.strftime("%Y-%m-%d %H:%M:%S") + ' [Savior 已失效]'
        # ------------------------------------------
        AdvAgree_TriggerRecord.objects.create(
            ID = IDS,\
            agree_name = 'Savior',\
            trigger_content = trigger_content,\
            create_time = create_time,\
        )

def Ascender():
    # 如何能在 savior 开始的14天内，生命力提升 10% 以上
    agreeinfo = AdvAgree.objects.filter(agree_name='Ascender').values()
    agreeinfo = list(agreeinfo)[0]
    if agreeinfo['agree_status'] == 'ready':
        pass
        now = datetime.datetime.now()
        seven_days_ago = now - datetime.timedelta(days=14)
        
        endlees_record = AdvAgree_TriggerRecord.objects.filter(agree_name='Savior').values()
        last_record = list(endlees_record)[-1]
        record_time = last_record['create_time']

        target_date = record_time # 用于搜索

        if seven_days_ago <= record_time <= now:

            # 查询 record_time那一天的生命力数据，如果没有则查询前一天，直到有记录为止
            while True:
                records = Vitality_Advance.objects.filter(create_time__date=record_time).values()
                if records.exists():
                    break
                target_date -= datetime.timedelta(days=1)
            
            # 极端情况下records没有数据，加入一个判断防止报错
            if records.exists():
                records = list(records)[0]
                vitality_value = records['Vitality']

            else:
                return HttpResponse(0)
            
            # 获取现在的值
            now_vita = Vitality_Advance.objects.all().values()
            now_vita = list(now_vita)[0]['Vitality']
            if now_vita > vitality_value *1.1:
                # 触发

                AdvAgree.objects.filter(agree_name='Ascender').update(
                    agree_status = 'trigger'
                )
                AdvAgree.objects.filter(agree_name='Savior').update(
                    agree_status = 'pending'
                )
                # 找ID服务器获取ID---------------------------
                headers = {"content-type":"application/x-www-form-urlencoded"}
                url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
                req = requests.post(url,headers=headers)
                # 用这个方式获取内容
                req = json.loads(req.text)
                IDS = req['ID']
                create_time_stamp = req['create_time_stamp']
                # 把时间戳换成时间
                create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
                # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
                token_str = str(IDS) + str(create_time_stamp)
                record_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()

                trigger_content = create_time.strftime("%Y-%m-%d %H:%M:%S") + ' [Ascender 已触发]'
                # ------------------------------------------
                AdvAgree_TriggerRecord.objects.create(
                    ID = IDS,\
                    agree_name = 'Ascender',\
                    trigger_content = trigger_content,\
                    create_time = create_time,\
                )

                # 加入协议内容的部分后续更新


        if seven_days_ago <= agreeinfo['create_time'] <= now:
            AdvAgree.objects.filter(agree_name='Ascender').update(
                agree_status = 'pending'
            )
            trigger_content = now.strftime("%Y-%m-%d %H:%M:%S") + ' [Ascender 失效]'
            # 找ID服务器获取ID---------------------------
            headers = {"content-type":"application/x-www-form-urlencoded"}
            url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
            req = requests.post(url,headers=headers)
            # 用这个方式获取内容
            req = json.loads(req.text)
            IDS = req['ID']
            create_time_stamp = req['create_time_stamp']
            # 把时间戳换成时间
            create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
            # 计算创建时间的时间戳，注意-----这里测试一下对比两次的hash是不是一样的----
            token_str = str(IDS) + str(create_time_stamp)
            record_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()

            trigger_content = create_time.strftime("%Y-%m-%d %H:%M:%S") + ' [Ascender 已失效]'
            # ------------------------------------------
            AdvAgree_TriggerRecord.objects.create(
                ID = IDS,\
                agree_name = 'Ascender',\
                trigger_content = trigger_content,\
                create_time = create_time,\
            )



def Eliminations():
    # 目前的章程机制还没有建立完善，暂时没有
    pass

def ArcticWolf():
    # arctic 到达第 10 阶段触发
    pass


# SITUATION: 'situation',  // 情势
# CONDITION: 'condition',  // 状况
# STRATEGY: 'strategy',    // 对策

context = []
max_context_length = 10


# def _generate_stream(prompt: str):
#     """通用的流式生成方法"""
#     def generate():
#         try:
#             buffer = ""  # 用于累积JSON
#             current_json = None  # 当前正在构建的JSON对象

#             response = ollama.generate(
#                 model="qwen2.5:32b",
#                 prompt=prompt,
#                 stream=True
#             )

#             for chunk in response:
#                 if chunk.get('response'):
#                     current_chunk = chunk['response']
#                     buffer += current_chunk
#                     print("Received chunk:", current_chunk)  # 调试输出

#                     # 如果缓冲区中有完整的JSON对象
#                     if buffer.count('{') == buffer.count('}') and '{' in buffer:
#                         try:
#                             # 尝试解析完整的JSON
#                             start = buffer.find('{')
#                             end = buffer.rfind('}') + 1
#                             json_str = buffer[start:end]

#                             # 验证并格式化JSON
#                             json_obj = json.loads(json_str)

#                             # 确保JSON对象有正确的结构
#                             if isinstance(json_obj, dict):
#                                 # 发送格式化的JSON
#                                 formatted_json = {
#                                     'type': json_obj.get('type', 'unknown'),
#                                     'data': json_obj.get('data', json_obj)
#                                 }
#                                 yield f"data: {json.dumps(formatted_json, ensure_ascii=False)}\n\n"
#                                 # 强制刷新响应
#                                 time.sleep(0.1)  # 可以调整延迟，以确保客户端收到数据

#                             # 清空缓冲区
#                             buffer = buffer[end:].strip()
#                             current_json = None

#                         except json.JSONDecodeError as e:
#                             print(f"Invalid JSON: {e}, buffer: {buffer}")
#                             # 保持缓冲区，等待更多数据
#                             continue

#                     # 进度处理
#                     elif buffer.strip().isdigit():
#                         try:
#                             progress = int(buffer.strip())
#                             if 0 <= progress <= 100:
#                                 progress_json = {
#                                     'type': 'progress',
#                                     'data': {'percent': progress}
#                                 }
#                                 yield f"data: {json.dumps(progress_json, ensure_ascii=False)}\n\n"
#                             buffer = ""
#                         except ValueError:
#                             pass

#             # 处理剩余的缓冲区
#             if buffer.strip():
#                 try:
#                     if buffer.count('{') == buffer.count('}') and '{' in buffer:
#                         json_obj = json.loads(buffer.strip())
#                         formatted_json = {
#                             'type': json_obj.get('type', 'unknown'),
#                             'data': json_obj.get('data', json_obj)
#                         }
#                         yield f"data: {json.dumps(formatted_json, ensure_ascii=False)}\n\n"
#                 except:
#                     print(f"Failed to parse remaining buffer: {buffer}")

#         except Exception as e:
#             print(f"Stream error: {e}")
#             error_json = {
#                 'type': 'error',
#                 'data': {'message': str(e)}
#             }
#             yield f"data: {json.dumps(error_json, ensure_ascii=False)}\n\n"

#         # 结束标记
#         yield "data: [DONE]\n\n"

#     return generate()
# ================== 混合检索核心模块 ==================
os.environ["HF_HUB_OFFLINE"] = "1"  # 强制使用本地模式
MODEL_PATHS = {
    "bge": "./models/bge-large-zh",
    "cross-encoder": "./models/ms-marco-MiniLM"
}

class HybridRetriever:
    def __init__(self):
        # self.encoder = SentenceTransformer('BAAI/bge-large-zh-v1.5')
        # self.cross_encoder = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')

        self.encoder = SentenceTransformer(MODEL_PATHS["bge"])
        self.cross_encoder = CrossEncoder(MODEL_PATHS["cross-encoder"])

        self.bm25 = None
        self.vector_index = None
        self.documents = []
        self.tokenized_docs = []
    
    def build_index(self, documents: list):
        """构建混合索引"""
        self.documents = documents
        
        # 向量索引
        embeddings = self.encoder.encode([d["content"] for d in documents])
        embeddings = np.array(embeddings).astype('float32')
        faiss.normalize_L2(embeddings)
        self.vector_index = faiss.IndexFlatIP(embeddings.shape[1])
        self.vector_index.add(embeddings)
        
        # BM25索引
        self.tokenized_docs = [list(jieba.cut(doc["content"])) for doc in documents]
        self.bm25 = BM25Okapi(self.tokenized_docs)
    
    def hybrid_search(self, query: str, top_k: int = 5, rerank_k: int = 20) -> list:
        """混合检索与排序"""
        # 多路召回
        vector_results = self._vector_search(query, k=rerank_k)
        bm25_results = self._bm25_search(query, k=rerank_k)
        
        # 结果融合
        combined = self._merge_results(vector_results, bm25_results)
        
        # 精排
        reranked = self._rerank(query, combined[:rerank_k])
        return reranked[:top_k]
    
    def _vector_search(self, query: str, k: int) -> list:
        """向量检索"""
        query_embed = self.encoder.encode([query])[0]
        query_embed = np.array([query_embed]).astype('float32')
        faiss.normalize_L2(query_embed)
        
        scores, indices = self.vector_index.search(query_embed, k)
        return [{
            "doc": self.documents[i],
            "score": float(scores[0][j]),
            "type": "vector"
        } for j, i in enumerate(indices[0])]
    
    def _bm25_search(self, query: str, k: int) -> list:
        """关键词检索"""
        tokenized_query = list(jieba.cut(query))
        doc_scores = self.bm25.get_scores(tokenized_query)
        top_indices = np.argsort(doc_scores)[::-1][:k]
        return [{
            "doc": self.documents[i],
            "score": float(doc_scores[i]),
            "type": "bm25"
        } for i in top_indices]
    
    def _merge_results(self, results_a: list, results_b: list) -> list:
        """结果融合策略"""
        seen_ids = set()
        merged = []
        for res in results_a + results_b:
            doc_id = res["doc"]["metadata"]["source"]
            if doc_id not in seen_ids:
                seen_ids.add(doc_id)
                merged.append(res)
            else:
                existing = next(x for x in merged if x["doc"]["metadata"]["source"] == doc_id)
                if res["score"] > existing["score"]:
                    merged.remove(existing)
                    merged.append(res)
        return sorted(merged, key=lambda x: x["score"], reverse=True)
    
    def _rerank(self, query: str, candidates: list) -> list:
        """交叉编码器重排序"""
        pairs = [(query, item["doc"]["content"]) for item in candidates]
        scores = self.cross_encoder.predict(pairs)
        for item, score in zip(candidates, scores):
            item["rerank_score"] = float(score)
        return sorted(candidates, key=lambda x: x["rerank_score"], reverse=True)

# ================== RAG 系统核心 ==================
class RAGSystem:
    def __init__(self):
        self.retriever = HybridRetriever()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=512,
            chunk_overlap=64,
            separators=["\n\n", "\n", "。", "！", "？", ".", "!", "?"]
        )
        self.context = {}
        self.supported_formats = {
            '.pdf': self._parse_pdf,
            '.docx': self._parse_docx,
            '.xlsx': self._parse_excel,
            '.xls': self._parse_excel,
            '.txt': self._parse_text,
            '.md': self._parse_text,
            '.json': self._parse_json
        }
        
        # PDF 处理配置
        self.pdf_config = {
            'min_line_length': 20,
            'max_line_length': 1000,
            'min_block_size': 50,
            'image_min_size': 100,
            'min_text_quality': 0.3  # 文本质量阈值
        }

        self.pdf_paths = [
            "./knowledge_base/4641396.pdf",  # 示例 PDF 文件
            "./knowledge_base/不完全信息下的群决策方法及应用_张里.pdf",
        ]

        self.xlsx_paths = [
            "./knowledge_base/Code_Num Model F资产表.xlsx",
            "./knowledge_base/3、Cooperate.xlsx",
        ]
        
        # 初始化知识库
        self.documents = []
        self.init_knowledge_base()

    def init_knowledge_base(self):
        """初始化知识库"""
        try:
            # 加载数据库文档
            db_documents = self._load_from_database()
            if db_documents:
                print(f"Loaded {len(db_documents)} database documents")
                self.documents.extend(db_documents)
            
            # 加载 PDF 文档
            pdf_documents = self._load_pdf_documents()
            if pdf_documents:
                print(f"Loaded {len(pdf_documents)} PDF documents")
                self.documents.extend(pdf_documents)
            
            # 加载 Excel 文档
            xlsx_documents = self._load_xlsx_documents()
            if xlsx_documents:
                print(f"Loaded {len(xlsx_documents)} Excel documents")
                self.documents.extend(xlsx_documents)
            
            # 构建检索索引
            if self.documents:
                print(f"Building index for {len(self.documents)} documents")
                self.retriever.build_index(self.documents)
                print("Index built successfully")
                
        except Exception as e:
            print(f"Error initializing knowledge base: {str(e)}")
            raise

    def _load_from_database(self):
        """改进的数据库加载方法"""
        try:
            from .models import KnowledgePage
            documents = []
            
            # 获取根页面
            root_pages = KnowledgePage.objects.filter(parent_pageID=0)
            
            for page in root_pages:
                try:
                    content = self._build_hierarchical_content(page)
                    if content:
                        documents.append({
                            "content": content,
                            "metadata": {
                                "source": f"db:{page.ID}",
                                "title": page.page_title,
                                "last_modified": page.last_modified.isoformat(),
                                "type": "database"
                            }
                        })
                except Exception as e:
                    print(f"Error processing page {page.ID}: {str(e)}")
                    continue
                    
            return documents
            
        except Exception as e:
            print(f"Error loading database documents: {str(e)}")
            return []

    def _load_pdf_documents(self):
        """加载并处理 PDF 文档"""
        documents = []
        for pdf_path in self.pdf_paths:
            try:
                if os.path.exists(pdf_path):
                    pdf_doc = self._parse_pdf(Path(pdf_path))
                    if pdf_doc['content']:
                        # 分块处理 PDF 内容
                        chunks = self.text_splitter.split_text(pdf_doc['content'])
                        for i, chunk in enumerate(chunks):
                            documents.append({
                                "content": chunk,
                                "metadata": {
                                    **pdf_doc['metadata'],
                                    "chunk_id": i,
                                    "source": f"pdf:{pdf_path}",
                                    "type": "pdf"
                                }
                            })
                        print(f"Processed PDF: {pdf_path}")
            except Exception as e:
                print(f"Error processing PDF {pdf_path}: {str(e)}")
                continue
        return documents
    
    def _load_xlsx_documents(self):
        """加载并处理 Excel 文档"""
        documents = []
        
        try:
            from openpyxl import load_workbook
            
            for xlsx_path in self.xlsx_paths:
                if not os.path.exists(xlsx_path):
                    print(f"Excel file not found: {xlsx_path}")
                    continue
                    
                try:
                    # 加载工作簿
                    wb = load_workbook(filename=xlsx_path, read_only=True, data_only=True)
                    print(f"Processing Excel file: {xlsx_path}")
                    
                    # 处理每个工作表
                    for sheet_name in wb.sheetnames:
                        try:
                            ws = wb[sheet_name]
                            print(f"Processing sheet: {sheet_name}")
                            
                            # 获取表格范围
                            max_row = ws.max_row
                            max_col = ws.max_column
                            
                            if max_row <= 1:
                                print(f"Skipping empty sheet: {sheet_name}")
                                continue
                                
                            # 获取表头
                            headers = []
                            for cell in ws[1]:
                                headers.append(str(cell.value or ''))
                            headers = [h for h in headers if h.strip()]  # 清理空表头
                            
                            # 基本信息
                            summary = [
                                f"文件名：{os.path.basename(xlsx_path)}",
                                f"工作表：{sheet_name}",
                                f"总行数：{max_row-1}",  # 减去表头
                                f"字段：{', '.join(headers)}"
                            ]
                            
                            # 分批处理数据（每30行一批，避免块太大）
                            chunk_size = 30
                            for chunk_start in range(2, max_row + 1, chunk_size):
                                chunk_end = min(chunk_start + chunk_size - 1, max_row)
                                
                                # 收集这个块的所有数据行
                                chunk_data = []
                                for row_idx in range(chunk_start, chunk_end + 1):
                                    row_data = []
                                    for col_idx, header in enumerate(headers, 1):
                                        cell_value = ws.cell(row=row_idx, column=col_idx).value
                                        if cell_value is not None:
                                            # 格式化数字和日期
                                            if isinstance(cell_value, (int, float)):
                                                cell_value = f"{cell_value:,}"
                                            elif isinstance(cell_value, datetime.datetime):
                                                cell_value = cell_value.strftime("%Y-%m-%d %H:%M:%S")
                                            row_data.append(f"{header}: {cell_value}")
                                    if row_data:  # 只添加非空行
                                        chunk_data.append(" | ".join(row_data))
                                
                                if chunk_data:  # 只处理非空块
                                    # 构建完整内容
                                    content = "\n".join([
                                        *summary,
                                        f"\n数据范围：第 {chunk_start-1} - {chunk_end-1} 行",  # 减1以匹配实际行号
                                        "\n数据内容：",
                                        *chunk_data
                                    ])
                                    
                                    # 添加文档
                                    doc = {
                                        "content": content,
                                        "metadata": {
                                            "source": f"xlsx:{xlsx_path}",
                                            "sheet_name": sheet_name,
                                            "chunk_id": (chunk_start - 2) // chunk_size,
                                            "row_range": f"{chunk_start-1}-{chunk_end-1}",
                                            "type": "excel",
                                            "total_rows": max_row - 1,
                                            "columns": headers
                                        }
                                    }
                                    documents.append(doc)
                                    print(f"Added chunk {(chunk_start - 2) // chunk_size + 1} "
                                        f"from sheet {sheet_name} ({len(chunk_data)} rows)")
                                
                        except Exception as e:
                            print(f"Error processing sheet {sheet_name}: {str(e)}")
                            continue
                            
                    wb.close()
                    print(f"Successfully processed {xlsx_path}: {len(documents)} chunks created")
                    
                except Exception as e:
                    print(f"Error processing Excel file {xlsx_path}: {str(e)}")
                    continue
                    
        except Exception as e:
            print(f"Error in Excel document processing: {str(e)}")
        
        print(f"Total Excel chunks processed: {len(documents)}")
        return documents

    def _build_hierarchical_content(self, page, depth=3) -> str:
        """修复的层级内容构建方法"""
        if depth <= 0:
            return ""
        
        try:
            # 使用修改后的 get_children 方法
            child_pages = page.get_children()
            
            # 构建当前页面内容
            content = [f"# {page.page_title}", page.page_content]
            
            # 递归构建子页面内容
            for child in child_pages:
                child_content = self._build_hierarchical_content(child, depth-1)
                if child_content:
                    content.append(child_content)
            
            return "\n\n".join(content)
            
        except Exception as e:
            print(f"Error building content for page {page.ID}: {str(e)}")
            return f"# {page.page_title}\n{page.page_content}"

    def _load_from_filesystem(self, base_path: str):
        """从文件系统加载文档"""
        try:
            for root, _, files in os.walk(base_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    ext = os.path.splitext(file)[1].lower()
                    
                    if ext in self.supported_formats:
                        try:
                            content = self.supported_formats[ext](file_path)
                            if content:
                                # 对内容进行分块
                                chunks = self.text_splitter.split_text(content)
                                
                                # 为每个分块创建文档
                                for i, chunk in enumerate(chunks):
                                    self.documents.append({
                                        "content": chunk,
                                        "metadata": {
                                            "source": f"file:{file_path}",
                                            "chunk": i + 1,
                                            "total_chunks": len(chunks),
                                            "type": ext[1:],  # 去掉点号
                                            "title": os.path.basename(file_path)
                                        }
                                    })
                        except Exception as e:
                            print(f"Error processing file {file_path}: {str(e)}")
                            continue
                            
        except Exception as e:
            print(f"Error loading from filesystem: {str(e)}")

    def _parse_pdf(self, file_path: Path) -> Dict:
        """修复的 PDF 解析方法"""
        try:
            doc = fitz.open(str(file_path))
            content = []
            metadata = {
                'title': doc.metadata.get('title', ''),
                'author': doc.metadata.get('author', ''),
                'subject': doc.metadata.get('subject', ''),
                'keywords': doc.metadata.get('keywords', ''),
                'page_count': len(doc),
                'file_name': file_path.name
            }
            
            for page_num, page in enumerate(doc):
                # 提取文本
                text = page.get_text()
                if text.strip():
                    content.append(f"\n=== 第 {page_num + 1} 页 ===\n{text}")
            
            doc.close()
            
            return {
                'content': '\n'.join(content),
                'metadata': metadata
            }
            
        except Exception as e:
            print(f"Error parsing PDF {file_path}: {str(e)}")
            return {'content': '', 'metadata': {'error': str(e)}}

    def _parse_excel(self, file_path: str) -> str:
        """解析 Excel 文件"""
        try:
            import pandas as pd
            
            content_parts = []
            # 读取所有sheet
            excel_file = pd.ExcelFile(file_path)
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(excel_file, sheet_name=sheet_name)
                
                # 添加sheet标题
                content_parts.append(f"\n## Sheet: {sheet_name}\n")
                
                # 转换为markdown表格格式
                markdown_table = df.to_markdown(index=False)
                if markdown_table:
                    content_parts.append(markdown_table)
                    
            return "\n\n".join(content_parts)
            
        except Exception as e:
            print(f"Error parsing Excel {file_path}: {str(e)}")
            return ""

    def _parse_docx(self, file_path: str) -> str:
        """解析 Word 文档"""
        try:
            doc = Document(file_path)
            content_parts = []
            
            # 处理段落
            for para in doc.paragraphs:
                if para.text.strip():
                    # 根据段落样式处理
                    if para.style.name.startswith('Heading'):
                        level = int(para.style.name[-1]) if para.style.name[-1].isdigit() else 1
                        content_parts.append(f"{'#' * level} {para.text}")
                    else:
                        content_parts.append(para.text)
            
            # 处理表格
            for table in doc.tables:
                table_rows = []
                # 添加表头
                header_row = " | ".join(cell.text for cell in table.rows[0].cells)
                table_rows.append(f"| {header_row} |")
                table_rows.append("|" + " --- |" * len(table.rows[0].cells))
                
                # 添加数据行
                for row in table.rows[1:]:
                    row_text = " | ".join(cell.text for cell in row.cells)
                    table_rows.append(f"| {row_text} |")
                
                content_parts.append("\n".join(table_rows))
            
            return "\n\n".join(content_parts)
            
        except Exception as e:
            print(f"Error parsing DOCX {file_path}: {str(e)}")
            return ""

    def _parse_text(self, file_path: str) -> str:
        """解析文本文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                # 尝试其他编码
                with open(file_path, 'r', encoding='gbk') as f:
                    return f.read()
            except Exception as e:
                print(f"Error parsing text file {file_path}: {str(e)}")
                return ""

    def _parse_json(self, file_path: str) -> str:
        """解析 JSON 文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return json.dumps(data, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error parsing JSON {file_path}: {str(e)}")
            return ""

    def _clean_text(self, text: str) -> str:
        """清理文本内容"""
        if not text:
            return ""
            
        # 基本清理
        text = text.strip()
        text = re.sub(r'\s+', ' ', text)  # 合并多个空白字符
        
        # 修复常见的排版问题
        text = re.sub(r'([a-zA-Z])-\s+([a-zA-Z])', r'\1\2', text)  # 连字符
        text = re.sub(r'(\d+)\s*\.\s*(\d+)', r'\1.\2', text)  # 数字间的点
        
        # 保留重要的格式标记
        text = re.sub(r'•\s*', '\n• ', text)  # 项目符号
        text = re.sub(r'(\d+)\.\s+', r'\n\1. ', text)  # 编号列表
        
        return text.strip()

    def _validate_text_block(self, text: str) -> bool:
        """验证文本块是否有效"""
        if not text:
            return False
            
        # 检查文本长度
        if len(text) < self.pdf_config['min_line_length']:
            return False
        if len(text) > self.pdf_config['max_line_length']:
            return False
            
        # 检查文本质量
        if text.count('\n') > len(text) / 10:  # 过多换行
            return False
            
        # 检查是否包含有意义的内容
        if not re.search(r'[a-zA-Z\u4e00-\u9fff]', text):  # 至少包含一个字母或中文字符
            return False
            
        # 计算文本质量分数
        quality_score = len(re.findall(r'[a-zA-Z\u4e00-\u9fff]', text)) / len(text)
        if quality_score < self.pdf_config['min_text_quality']:
            return False
            
        return True

    def retrieve_context(self, query: str, k: int = 3) -> list:
        """检索上下文，支持多源检索"""
        results = self.retriever.hybrid_search(query, top_k=k)
        
        # 格式化检索结果
        formatted_results = []
        for i, res in enumerate(results):
            source_type = res["doc"]["metadata"].get("type", "unknown")
            source_id = res["doc"]["metadata"].get("source", "unknown")
            
            formatted_result = {
                "content": res["doc"]["content"],
                "source": f"[{i+1}] {source_type}:{source_id}",
                "score": res["rerank_score"],
                "metadata": res["doc"]["metadata"]
            }
            formatted_results.append(formatted_result)
            
        return formatted_results

    def _process_documents(self, documents: list) -> list:
        """统一处理文档"""
        processed_docs = []
        
        for doc in documents:
            # 确保文档格式统一
            if isinstance(doc, dict) and "content" in doc and "metadata" in doc:
                processed_docs.append(doc)
            else:
                print(f"Skipping invalid document format: {doc}")
                
        return processed_docs

# 全局RAG实例
rag_system = RAGSystem()

def _generate_stream(prompt: str, conversation_id: str):
    """增强的流式生成方法"""
    def generate():
        try:
            # 构建增强提示词
            enhanced_prompt = f"""
            {prompt}
            """

            print(enhanced_prompt,'enhanced_prompt')
            
            response = ollama.generate(
                model="deepseek-r1:32b",
                prompt=enhanced_prompt,
                stream=True
            )
            
            full_response = ""
            print('response',response)
            for chunk in response:
                if chunk.get('response'):
                    current_chunk = chunk['response']
                    full_response += current_chunk
                    
                    # 流式输出处理
                    yield f"data: {json.dumps({'type': 'content', 'data': current_chunk}, ensure_ascii=False)}\n\n"

                    print('chunk:',current_chunk)
            
            # 保存带上下文的对话记录
            if conversation_id in context:
                context[conversation_id].append({
                    "role": "assistant",
                    "content": full_response.strip(),
                })
                
            yield "data: [DONE]\n\n"
        
        except Exception as e:
            error_json = {'type': 'error', 'data': {'message': str(e)}}
            yield f"data: {json.dumps(error_json, ensure_ascii=False)}\n\n"
    return generate()

def _generate_sync(prompt: str) -> str:
    """通用的同步生成方法"""
    try:
        response = ollama.generate(
            model="qwen2.5:32b",
            prompt=prompt,
            stream=False  # 关闭流式响应
        )
        # 返回完整响应
        if isinstance(response, dict) and 'response' in response:
            return response['response']
        else:
            return json.dumps({
                'error': 'Invalid response format',
                'response': str(response)
            }) 
    except Exception as e:
        return json.dumps({
            'error': str(e)
        })

def _save_to_context(role: str, content: str):
    """保存对话到上下文"""
    context.append({"role": role, "content": content})
    # 保持上下文在最大长度以内
    if len(context) > max_context_length:
        context.pop(0)

@csrf_exempt
def submitLLM_MakeStrategy(request):
    try:
        
        # """生成策略的函数"""
        # data = request.POST
        # situation = data['strategy_text']
        # print(situation,'submitLLM_MakeStrategy')

        # strategy_prompt = f"""
        # # 作为一个专业的战略分析师，请基于以下情况生成详细的策略建议：
        # ##（注意，你的任务是生成策略，不要生成无关的信息）

        # 情况描述：
        # {situation}

        # 请按照以下格式提供策略建议：
        # 1. 形势分析
        # 2. 关键挑战
        # 3. 战略目标
        # 4. 具体行动建议
        # 5. 预期成果
        # 6. 风险评估

        # 要求：
        # - 保持客观专业
        # - 提供具体可行的建议
        # - 考虑多个维度
        # - 注重实操性

        # # 输出格式：JSON
        # ## 请严格按照 JSON 格式输出，并返回 JSON 字符串，除了 JSON数据以外，不要回答其他描述语
        # ### 输出格式示例：
        # {{
        #     "situation": "A公司用70%余额高于市场价收购B公司用于战略转型",
        #     "possible_outcomes": [
        #         {{
        #             "condition": "B公司股东抵制收购",
        #             "probability": "0.4",
        #             "strategies": [
        #                 {{
        #                     "strategy": "提高收购价格并承诺保留现有管理层",
        #                     "effectiveness": 8,
        #                     "subsequent_situations": [
        #                         {{
        #                             "status": "收购成本过高影响现金流",
        #                             "probability": "0.6",
        #                             "strategies": [
        #                                 {{
        #                                     "strategy": "寻求战略投资者共同收购",
        #                                     "effectiveness": 7
        #                                 }}
        #                             ]
        #                         }}
        #                     ]
        #                 }}
        #             ]
        #         }},
        #         {{
        #             "condition": "收购后整合困难",
        #             "probability": "0.7",
        #             "strategies": [
        #                 {{
        #                     "strategy": "制定详细的整合计划和时间表",
        #                     "effectiveness": 6,
        #                     "subsequent_situations": [
        #                         {{
        #                             "condition": "核心员工流失",
        #                             "probability": "0.5",
        #                             "strategies": [
        #                                 {{
        #                                     "strategy": "设计留任激励方案",
        #                                     "effectiveness": 8
        #                                 }}
        #                             ]
        #                         }}
        #                     ]
        #                 }}
        #             ]
        #         }},
        #         {{
        #             "condition": "市场对高溢价收购反应负面",
        #             "probability": "0.8",
        #             "strategies": [
        #                 {{
        #                     "strategy": "发布详细的战略协同分析报告",
        #                     "effectiveness": 7,
        #                     "subsequent_situations": [
        #                         {{
        #                             "condition": "投资者要求更多财务细节",
        #                             "probability": "0.6",
        #                             "strategies": [
        #                                 {{
        #                                     "strategy": "召开投资者说明会详细解释",
        #                                     "effectiveness": 8
        #                                 }}
        #                             ]
        #                         }}
        #                     ]
        #                 }}
        #             ]
        #         }}
        #     ]
        # }}

        # 要求：
        # 1. 严格按照示例JSON格式输出
        # 2. 每个状况必须包含probability（0-1之间）
        # 3. 每个对策必须包含effectiveness（1-10分）
        # 4. 保持JSON格式的完整性和正确性
        # 5. 除了JSON数据外不要输出其他内容
        # """
        
        # _save_to_context("user", situation)
        # response = StreamingHttpResponse(
        #     _generate_sync(strategy_prompt),
        #     content_type='text/event-stream'
        # )
        

        # test_json =  {
        #     "situation": "A公司用70%余额高于市场价收购B公司用于战略转型",
        #     "possible_outcomes": [
        #         {
        #             "condition": "B公司股东抵制收购",
        #             "probability": "0.4",
        #             "strategies": [
        #                 {
        #                     "strategy": "提高收购价格并承诺保留现有管理层",
        #                     "effectiveness": 8,
        #                     "subsequent_situations": [
        #                         {
        #                             "status": "收购成本过高影响现金流",
        #                             "probability": "0.6",
        #                             "strategies": [
        #                                 {
        #                                     "strategy": "寻求战略投资者共同收购",
        #                                     "effectiveness": 7
        #                                 }
        #                             ]
        #                         }
        #                     ]
        #                 }
        #             ]
        #         },
        #         {
        #             "condition": "收购后整合困难",
        #             "probability": "0.7",
        #             "strategies": [
        #                 {
        #                     "strategy": "制定详细的整合计划和时间表",
        #                     "effectiveness": 6,
        #                     "subsequent_situations": [
        #                         {
        #                             "condition": "核心员工流失",
        #                             "probability": "0.5",
        #                             "strategies": [
        #                                 {
        #                                     "strategy": "设计留任激励方案",
        #                                     "effectiveness": 8
        #                                 }
        #                             ]
        #                         }
        #                     ]
        #                 }
        #             ]
        #         },
        #         {
        #             "condition": "市场对高溢价收购反应负面",
        #             "probability": "0.8",
        #             "strategies": [
        #                 {
        #                     "strategy": "发布详细的战略协同分析报告",
        #                     "effectiveness": 7,
        #                     "subsequent_situations": [
        #                         {
        #                             "condition": "投资者要求更多财务细节",
        #                             "probability": "0.6",
        #                             "strategies": [
        #                                 {
        #                                     "strategy": "召开投资者说明会详细解释",
        #                                     "effectiveness": 8
        #                                 }
        #                             ]
        #                         }
        #                     ]
        #                 }
        #             ]
        #         }
        #     ]
        # }

        '''
            {{"situation": "初始情况..."}}
            {{"outcome": {{"condition": "状态1", "probability": 80}}}}
            {{"strategy": {{"parent_status_id": "status_1", "strategy": {{"strategy": "策略1", "effectiveness": 8}}}}}
            {{"progress": 45}}
        '''
        
        # 设置必要的响应头
        # response['X-Accel-Buffering'] = 'no'
        # response['Cache-Control'] = 'no-cache'
        
        # print(response,'response')
        return HttpResponse(200)
    except Exception as e:
        print(f'Error: {e}')
        return JsonResponse({'error': str(e)}, status=500)

# 使用 OrderedDict 来限制最大会话数量，避免内存泄漏
MAX_CONVERSATIONS = 1000
CONVERSATION_TIMEOUT = 3600  # 会话超时时间（秒）
conversations = OrderedDict()

def clean_expired_conversations():
    """清理过期的会话"""
    current_time = time.time()
    expired = []
    for conv_id in conversations:
        if current_time - conversations[conv_id]['last_active'] > CONVERSATION_TIMEOUT:
            expired.append(conv_id)
    
    for conv_id in expired:
        del conversations[conv_id]

# 接收小机器人的消息
@csrf_exempt

def submitLLM_AIChatMessage_KN(request):
    try:
        data = json.loads(request.body)
        chat_text = data.get('message', '')
        conversation_id = data.get('conversationId', '')
        
        # 对话管理
        if not conversation_id or conversation_id not in rag_system.context:
            conversation_id = str(uuid.uuid4())
            rag_system.context[conversation_id] = []
        
        rag_system.context[conversation_id].append({"role": "user", "content": chat_text})
        
        # 检索增强
        rag_context = rag_system.retrieve_context(chat_text)
        print(rag_context,'rag_context')
        # 构建提示词
        conversation_history = f"""
        [知识上下文]
        {''.join([ctx['content'] for ctx in rag_context])}

        [对话历史]
        {format_conversation_history(rag_system.context[conversation_id][-5:])}

        请根据以上信息专业地回答：
        {chat_text}

        请遵循以下回答规范：
            1. 优先使用知识库内容（标注来源编号如[1]）
            2. 对复杂概念分步骤解释
            3. 区分事实陈述和推测内容
        """

        # 生成流式响应
        response = StreamingHttpResponse(
            _generate_stream(conversation_history, conversation_id),
            content_type='text/event-stream'
        )
        
        # 响应头设置
        response['Cache-Control'] = 'no-cache'
        response['X-Accel-Buffering'] = 'no'
        response['Access-Control-Allow-Origin'] = '*'
        response['X-Conversation-ID'] = conversation_id
        
        return response
    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

    # except json.JSONDecodeError:
    #     return JsonResponse({'error': 'Invalid JSON'}, status=400)
    # except Exception as e:
    #     return JsonResponse({'error': str(e)}, status=500)
    
def format_conversation_history(history: list) -> str:
    return "\n".join(
        f"{'用户' if msg['role']=='user' else '助手'}: {msg['content']}" 
        for msg in history
    )
    

@csrf_exempt
def submitLLM_MakeStrategy_stream(request):
    try:
        data = request.POST
        situation = data['strategy_text']
        strategy_id = data.get('strategy_id')
        
        # 生成会话ID
        conversation_id = f"strategy_{strategy_id}_{int(time.time())}" if strategy_id else f"strategy_{int(time.time())}"
        
        # 获取历史上下文
        history = []
        if conversation_id in context:
            history = [f"{msg['role']}: {msg['content']}" for msg in context[conversation_id]]
        
        # 构建系统提示词
        system_prompt = """你是一个专业的战略分析师。你需要基于给定情况生成完整的策略树。
        你必须严格按照JSON格式输出，每个节点都是一个独立的JSON对象。
        除了JSON数据外，不要输出任何其他内容。"""
        
        # 构建完整的提示词，包含历史记录
        full_prompt = f"""
        {system_prompt}

        历史对话：
        {''.join(history) if history else '无历史对话'}

        基于以下情况，生成一个完整的策略树：

        情况描述：
        {situation}

        输出格式要求：
        1. 根节点（情况概述）：
        {{"type": "root", "situation": "具体情况描述"}}

        2. 状态节点（可能出现的情况）：
        {{"type": "outcome", "data": {{
            "id": "outcome_数字",
            "condition": "具体状态描述",
            "probability": 概率值  # 0到1之间的小数
        }}}}

        3. 策略节点（应对措施）：
        {{"type": "strategy", "data": {{
            "parent_id": "outcome_数字",
            "strategy": "具体策略描述",
            "effectiveness": 评分  # 1到10之间的整数
        }}}}

        4. 进度更新：
        {{"type": "progress", "data": {{"percent": 进度值}}}}

        要求：
        1. 每个节点必须是完整且独立的JSON
        2. 每个JSON对象后必须有换行符
        3. 策略必须具体且可执行
        4. 概率和评分必须合理
        5. 描述必须专业、清晰、简洁

        生成顺序：
        1. 首先输出根节点
        2. 依次输出状态节点
        3. 为每个状态输出策略节点
        4. 定期更新进度
        """

        # 保存当前用户输入到上下文
        if conversation_id not in context:
            context[conversation_id] = []
        context[conversation_id].append({
            "role": "user",
            "content": situation
        })

        # 创建JSON验证器
        def validate_json(text):
            try:
                data = json.loads(text)
                # 验证必要字段
                if "type" not in data:
                    return False, "Missing 'type' field"
                # 根据类型验证其他字段
                if data["type"] == "root" and "situation" not in data:
                    return False, "Missing 'situation' in root node"
                elif data["type"] == "outcome" and "data" not in data:
                    return False, "Missing 'data' in outcome node"
                elif data["type"] == "strategy" and "data" not in data:
                    return False, "Missing 'data' in strategy node"
                return True, data
            except json.JSONDecodeError:
                return False, "Invalid JSON format"

        # 创建流式响应
        def stream_response():
            try:
                response = ollama.generate(
                    model="qwen2.5:32b",
                    prompt=full_prompt,  # 使用完整提示词
                    stream=True
                )

                buffer = ""
                for chunk in response:
                    if chunk.get('response'):
                        print(chunk['response'],'chunk')
                        current_chunk = chunk['response']
                        buffer += current_chunk
                        
                        # 尝试找到完整的JSON对象
                        while '\n' in buffer:
                            line, buffer = buffer.split('\n', 1)
                            line = line.strip()
                            if not line:
                                continue
                                
                            # 验证JSON
                            is_valid, result = validate_json(line)
                            if is_valid:
                                yield f"data: {line}\n\n"
                            else:
                                print(f"Invalid JSON: {result}")
                                continue

                # 处理最后的缓冲区
                if buffer.strip():
                    is_valid, result = validate_json(buffer)
                    if is_valid:
                        yield f"data: {buffer}\n\n"

                # 保存助手回复到上下文
                context[conversation_id].append({
                    "role": "assistant",
                    "content": buffer.strip()
                })

                yield "data: [DONE]\n\n"

            except Exception as e:
                error_msg = f"Error during strategy generation: {str(e)}"
                print(error_msg)
                yield f"data: {json.dumps({'type': 'error', 'message': error_msg}, ensure_ascii=False)}\n\n"

        response = StreamingHttpResponse(
            stream_response(),
            content_type='text/event-stream'
        )
        
        response['X-Accel-Buffering'] = 'no'
        response['Cache-Control'] = 'no-cache'
        response['Access-Control-Allow-Origin'] = '*'
        
        return response

    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=500)


    
def make_situation_groups(base_situation: str, variables: List[str]) -> str:
    """生成情势组合的函数"""
    groups_prompt = f"""
    基于以下基础情况和变量，生成不同的情势组合：

    基础情况：
    {base_situation}

    考虑变量：
    {json.dumps(variables, ensure_ascii=False, indent=2)}

    请生成：
    1. 最可能情况
    2. 最理想情况
    3. 最差情况
    4. 其他可能的关键变体

    对每种情况进行简要分析和概率评估。
    """
    
    _save_to_context("user", f"Base: {base_situation}\nVariables: {variables}")
    return _generate_stream(groups_prompt)

def analyze_risk(strategy: str) -> str:
    """策略风险分析函数"""
    risk_prompt = f"""
    请对以下策略进行全面的风险分析：

    策略内容：
    {strategy}

    请从以下方面进行分析：
    1. 执行风险
    2. 资源风险
    3. 时间风险
    4. 外部环境风险
    5. 应对建议

    对每个风险点进行：
    - 风险等级评估（高/中/低）
    - 发生概率
    - 影响程度
    - 具体防范措施
    """
    
    _save_to_context("user", f"Strategy for risk analysis: {strategy}")
    return _generate_stream(risk_prompt)

def evaluate_strategy(strategy: str, criteria: List[str]) -> str:
    """策略评估函数"""
    eval_prompt = f"""
    请根据以下标准对策略进行评估：

    策略内容：
    {strategy}

    评估标准：
    {json.dumps(criteria, ensure_ascii=False, indent=2)}

    请提供：
    1. 每个标准的得分（1-10分）
    2. 详细评分理由
    3. 改进建议
    4. 总体评价
    """
    
    _save_to_context("user", f"Strategy for evaluation: {strategy}")
    return _generate_stream(eval_prompt)

def optimize_strategy(strategy: str, feedback: str) -> str:
    """策略优化函数"""
    optimize_prompt = f"""
    基于反馈对策略进行优化：

    原始策略：
    {strategy}

    收到的反馈：
    {feedback}

    请提供：
    1. 需要改进的具体方面
    2. 优化后的完整策略
    3. 改进点说明
    4. 预期改进效果
    """
    
    _save_to_context("user", f"Strategy: {strategy}\nFeedback: {feedback}")
    return _generate_stream(optimize_prompt)

def clear_context():
    """清除上下文历史"""
    context = []
    return "Context cleared successfully."

def get_context_summary() -> str:
    """获取上下文摘要"""
    if not context:
        return "No context available."
        
    summary_prompt = f"""
    请对以下对话历史进行简要总结：

    {json.dumps(context, ensure_ascii=False, indent=2)}

    提供：
    1. 主要讨论主题
    2. 关键决策点
    3. 重要结论
    """
    
    return _generate_stream(summary_prompt)