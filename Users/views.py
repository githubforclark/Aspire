from django.shortcuts import render

# Create your views here.
from django.utils import timezone
from django.shortcuts import render,HttpResponse
from django.http import JsonResponse
from Users.models import *
import json
import datetime
import time
import openpyxl as pyx
import requests
import random
import hashlib
import pytz
from django.db.models import Q
# 安全解析
import ast
import re
from django.views.decorators.csrf import csrf_protect,csrf_exempt
from django.middleware.csrf import get_token
from django.middleware import csrf
from django.contrib.auth import authenticate, login as auth_login

class ComplexEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime.datetime):
            return obj.strftime('%Y-%m-%d %H:%M:%S')
        else:
            return json.JSONEncoder.default(self, obj)
        
def personcenter(request):
    return render(request,'personcenter.html')


# Create your views here.
@csrf_exempt # 在开发阶段为方便调试，我们暂时禁用CSRF保护
def register_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            username = data.get('username')
            password = data.get('password')

            if not username or not password:
                return JsonResponse({'status': 'error', 'message': '用户名和密码不能为空'}, status=400)

            if UserProfile.objects.filter(username=username).exists():
                return JsonResponse({'status': 'error', 'message': '用户名已存在'}, status=409)

            # 使用 Django 的 create_user 方法，它会自动处理密码哈希
            user = UserProfile.objects.create_user(username=username, password=password)
            return JsonResponse({'status': 'success', 'message': '注册成功'}, status=201)

        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': '无效的请求格式'}, status=400)
    
    return JsonResponse({'status': 'error', 'message': '仅支持 POST 方法'}, status=405)


@csrf_exempt # 在开发阶段为方便调试，我们暂时禁用CSRF保护
def login_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            username = data.get('username')
            password = data.get('password')

            # 使用 Django 的 authenticate 方法来验证用户
            user = authenticate(request, username=username, password=password)

            if user is not None:
                # 验证成功
                # auth_login(request, user) # 如果使用 session，则需要此行
                return JsonResponse({'status': 'success', 'message': '登录成功'})
            else:
                # 验证失败
                return JsonResponse({'status': 'error', 'message': '用户名或密码错误'}, status=401)

        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': '无效的请求格式'}, status=400)
            
    return JsonResponse({'status': 'error', 'message': '仅支持 POST 方法'}, status=405)


# def getuserticket(request):
#     usertickinfo = UserHaveTicket.objects.filter(Have_Status='open').values()
#     usertickinfo = list(usertickinfo)

#     all = {
#         'utinfo': usertickinfo
#     }

#     return HttpResponse(json.dumps(all,cls=ComplexEncoder))

# def gtticketnuminfo(request):
#     data = request.POST
#     Offering_ID = data['Offering_ID']
#     ticketinfo = UserHaveTicket.objects.filter(Have_Status='open').filter(OfferingID=Offering_ID).values()
#     ticketnum = len(ticketinfo)

#     all = {
#         'ticketinfo': ticketnum
#     }

#     return HttpResponse(json.dumps(all,cls=ComplexEncoder))

# def ApplyTickets(request):
#     try:
#         data = request.POST
#         Offering_ID = data['Offering_ID']
#         applyNumber = int( data['applyNumber'] )
#         record_applynum = applyNumber

#         ticketinfo = UserHaveTicket.objects.filter(Have_Status='open').filter(OfferingID=Offering_ID).values()
#         ticketinfo = list(ticketinfo)

#         for i in ticketinfo:
#             if applyNumber > 0:
#                 tID = i['TicketID']
#                 UserHaveTicket.objects.filter(TicketID=tID).update(Have_Status='used')

#                 Offering_Value = i['Offering_Value']
#                 Offering_Name = i['Offering_Name']

#             applyNumber -= 1

#         # 增加offering的使用量
#         # offinfo = FoundationOffering.objects.filter(ID=Offering_ID).values()
#         offinfo = list(offinfo)[0]
#         Offering_Surplus = offinfo['Offering_Surplus']
#         cur_Offering_Surplus = Offering_Surplus + record_applynum
#         # FoundationOffering.objects.filter(ID=Offering_ID).update(Offering_Surplus=cur_Offering_Surplus)
        
#         # 记录日志
#         # 找ID服务器获取ID---------------------------
#         headers = {"content-type":"application/x-www-form-urlencoded"}
#         url = 'http://127.0.0.1:8111/LongLadder/IDServer/'
#         req2 = requests.post(url,headers=headers)
#         req2 = json.loads(req2.text)
#         IDS = req2['ID']
#         create_time_stamp = req2['create_time_stamp']
#         create_time = datetime.datetime.fromtimestamp(create_time_stamp,pytz.timezone('UTC'))
#         create_time = create_time.astimezone(pytz.timezone('Asia/Shanghai'))
#         token_str = str(IDS) + str(create_time_stamp)
#         log_token = hashlib.new('sha256',token_str.encode('utf-8')).hexdigest()
#         #---------------------------

#         Log_info = '[%s] 使用了 %s 张面额 %s 的 %s' %(create_time, record_applynum, Offering_Value, Offering_Name)

#         UserLogs.objects.create(
#             ID = IDS,\
#             log_Token = log_token,\
#             objectID = Offering_ID,\
#             Log_info = Log_info,\
#             create_time = create_time
#         )


#         return HttpResponse(200)

#     except Exception as e:
#         print('行号', e.__traceback__.tb_lineno)
#         print(e)
