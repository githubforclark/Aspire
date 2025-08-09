# -- coding: utf-8 --**
from django.utils import timezone
from django.shortcuts import render,HttpResponse
from django.shortcuts import get_object_or_404
from Users.models import *
from Aspire.models import *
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
from django.db.models import Q
# 安全解析
import ast
import re
from django.views.decorators.csrf import csrf_protect,csrf_exempt
from django.middleware.csrf import get_token
from django.middleware import csrf
from django.db import transaction
from django.http import JsonResponse, FileResponse

# 文件存储
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from urllib.parse import quote,urljoin, urlparse
from bs4 import BeautifulSoup
from uuid import UUID
#LLM
from typing import Dict, List, Optional, Any, Union
# import ollama
from django.http import StreamingHttpResponse,JsonResponse

import uuid
from collections import defaultdict
from collections import OrderedDict

import numpy as np
import faiss

from langchain.text_splitter import RecursiveCharacterTextSplitter

from pathlib import Path
import PyPDF2
import textract  # 需要安装 textract 和依赖库

from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder
import jieba
import threading 
from PIL import Image
import io
import numpy as np
from typing import List, Dict, Tuple, Optional
import re
import logging
import pandas as pd
from django.db.models import Max #

from llama_index.core import (
    VectorStoreIndex,
    ServiceContext,
    StorageContext,
    Settings,
    load_index_from_storage,
)

from llama_index.core import (
    VectorStoreIndex,
    ServiceContext,
    StorageContext,
    Settings,
    load_index_from_storage,
    Document
)
from llama_index.core.node_parser import SimpleNodeParser
from llama_index.core.prompts import PromptTemplate
from llama_index.llms.ollama import Ollama
from langchain_ollama.llms import OllamaLLM
from llama_index.core.chat_engine import ContextChatEngine

from llama_index.core.callbacks import CallbackManager
from langfuse.llama_index import LlamaIndexCallbackHandler
from langfuse import Langfuse

logger = logging.getLogger(__name__)

# 向量化
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.core.chat_engine.types import ChatMessage  # 添加导入
from sentence_transformers import SentenceTransformer

# Agent
from langchain.agents import Tool, AgentExecutor, LLMSingleActionAgent
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
from langchain.prompts import StringPromptTemplate
from langchain.schema import BasePromptTemplate
from langchain.chains.llm import LLMChain
from langchain.schema import AgentAction, AgentFinish, Document, OutputParserException
from langchain.agents.agent import AgentOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from langchain_core.runnables.base import Runnable
from langchain.chains.base import Chain
from langchain_core.language_models import BaseChatModel, BaseLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.messages import HumanMessage, AIMessage
from django.contrib.auth.decorators import login_required

# Agent 的各种 Tools
# from langchain.tools import BaseTool, DuckDuckGoSearchRun, WikipediaQueryRun
# from langchain.tools.python.tool import PythonREPLTool
from langchain.utilities import WikipediaAPIWrapper
from langchain.tools.file_management import (
    ReadFileTool,
    WriteFileTool,
    ListDirectoryTool
)
from langchain.tools.human.tool import HumanInputRun
from duckduckgo_search import DDGS
import aiohttp
import asyncio

# muilt  -Agent
from crewai import Agent, Task, Crew, Process

# from langchain.chat_models import ChatOpenAI
# from langchain.embeddings import OpenAIEmbeddings
from asgiref.sync import async_to_sync
import asyncio

from pydantic import BaseModel, Field, ConfigDict

# 文件读取
import fitz  # PyMuPDF
from docx import Document as DocxDocument
import schedule
from bs4 import BeautifulSoup

# ✨ 引入“巨兽”的核心组件，用来解析 url
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
import undetected_chromedriver as uc

"""
pip install json_repair
pip install chromadb
pip install appdirs
pip install blinker
pip install jsonref
pip install opentelemetry-exporter-otlp-proto-http
 pip install litellm

"""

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

# def StrategyView(request,str_id):
#     try:
#         strData = Strategy.objects.filter(ID=str_id).values()
#         strData = list(strData)[0]

#         return render(request, 'strategy.html', {'strData':strData})
#     except Exception as e:
#         print(e)
#         print('行号', e.__traceback__.tb_lineno)

# def TableStrategy_for_cons(request):
#     try:
#         data = request.POST
#         cons_id = data['consID']
#         strategy_list = Strategy.objects.all().values()
#         strategy_list = list(strategy_list)

#         data = {
#             'strategy_list' : strategy_list,
#         }
#         return HttpResponse(json.dumps(data,cls=ComplexEncoder))
#     except Exception as e:
#         print(e)
#         print('行号', e.__traceback__.tb_lineno)

# def GetAllStrategy_for_cons(request):
#     try:
#         data = request.POST
#         cons_id = data['constitution_id']
#         strategy_list = Strategy.objects.all().values()
#         strategy_list = list(strategy_list)

#         data = {
#             'strategy_list' : strategy_list,
#         }
#         return HttpResponse(json.dumps(data,cls=ComplexEncoder))
#     except Exception as e:
#         print(e)
#         print('行号', e.__traceback__.tb_lineno)


# def GetSituationlist_for_strategy(request):
#     try:
#         data = request.POST
#         strategy_id = data['strategy_id']
#         situation_list = StrategySituation.objects.filter(strategy_ID=strategy_id).order_by('-create_time').values()
#         situation_list = list(situation_list)

#         situation_group_list = StrategySituationGroup.objects.filter(strategy_ID=strategy_id).order_by('-create_time').values()
#         situation_group_list = list(situation_group_list)

#         data = {
#             'situation_list' : situation_list,
#             'situation_group_list' : situation_group_list,
#         }
#         return HttpResponse(json.dumps(data,cls=ComplexEncoder))
#     except Exception as e:
#         print(e)
#         print('行号', e.__traceback__.tb_lineno)


# def DeleteSituation(request):
#     """
#     删除节点及其所有子节点
#     """
#     try:
#         data = request.POST
#         node_id = data['situation_id']

#         print(node_id,'node_id,strategy_id')

#         # 递归获取所有子节点ID
#         def get_all_child_ids(node_id, collected_ids=None):
#             if collected_ids is None:
#                 collected_ids = set()
            
#             # 获取直接子节点
#             children = StrategySituation.objects.filter(parents_ID=node_id)
#             for child in children:
#                 child_id = child.ID
#                 collected_ids.add(child_id)
#                 # 递归获取子节点的子节点
#                 get_all_child_ids(child_id, collected_ids)
            
#             return collected_ids

#         # 开始数据库事务
#         with transaction.atomic():
#             # 1. 获取所有需要删除的节点ID（包括子节点）
#             all_node_ids = get_all_child_ids(node_id)
#             # 添加当前节点ID
#             all_node_ids.add(int(node_id))

#             # 2. 检查是否是根节点
#             node = StrategySituation.objects.get(ID=node_id)
#             if node.situation_is_root:
#                 # 如果是根节点，同时删除对应的情势组
#                 StrategySituationGroup.objects.filter(
#                     ID=node_id,
#                 ).delete()

#             # 3. 删除所有相关节点
#             StrategySituation.objects.filter(ID__in=all_node_ids).delete()

#             # 4. 返回所有被删除的节点ID
#             return JsonResponse({
#                 'success': True,
#                 'message': '删除成功',
#                 'deleted_ids': list(all_node_ids)  # 返回所有被删除的节点ID
#             })

#     except StrategySituation.DoesNotExist:
#         return JsonResponse({
#             'success': False,
#             'message': '节点不存在'
#         })
#     except Exception as e:
#         print(f"Error deleting situation: {str(e)}")
#         # 获取详细的错误信息和堆栈跟踪
#         import traceback
#         error_details = traceback.format_exc()
#         print(f"Error details: {error_details}")
        
#         return JsonResponse({
#             'success': False,
#             'message': f'删除失败: {str(e)}'
#         })

# def DeleteSituationGroup(request):
#     try:
#         data = request.POST
#         root_node_id = data['root_node_id']
#         strategy_id = data['strategy_id']

#         def get_all_child_ids(node_id, collected_ids=None):
#             if collected_ids is None:
#                 collected_ids = set()
#             # 获取直接子节点
#             children = StrategySituation.objects.filter(parents_ID=node_id)
#             for child in children:
#                 collected_ids.add(child.ID)
#                 # 递归获取子节点的子节点
#                 get_all_child_ids(child.ID, collected_ids)
#             return collected_ids
        
#         # 开始数据库事务
#         with transaction.atomic():
#             # 1. 获取所有需要删除的节点ID
#             all_node_ids = get_all_child_ids(root_node_id)
#             # 添加根节点ID
#             all_node_ids.add(int(root_node_id))

#             # 2. 删除情势组记录
#             StrategySituationGroup.objects.filter(ID=root_node_id,strategy_ID=strategy_id).delete()
#             # 3. 删除所有相关节点
#             StrategySituation.objects.filter(ID__in=all_node_ids).delete()
#         return HttpResponse(200)
    
#     except Exception as e:
#         print(e)
#         print('行号', e.__traceback__.tb_lineno)

# @csrf_exempt
# def SaveSituationNode(request):
#     try:
#         data = request.POST
#         print(data,'data')
#         strategy_id = data['strategy_id']
#         parent_id = data['parent_id']
#         print(strategy_id,parent_id,'parent_id')
#         situation_type = data['situation_type']
#         situation_content = data['situation_content']
#         is_root = data['is_root']

#         ssinfo = StrategySituation.objects.create(
#             strategy_ID=strategy_id,
#             situation_is_root=is_root,
#             parents_ID=parent_id,
#             situation_type=situation_type,
#             situation_content=situation_content,
#         )
#         new_id = ssinfo.ID  # 或者使用 ssinfo.pk

#         if is_root == 'True':
#             StrategySituationGroup.objects.create(
#                 ID=new_id,
#                 strategy_ID=strategy_id,
#                 situation_group_title=situation_content,
#             )

#         data = {
#             'new_id' : new_id,
#         }

#         return HttpResponse(json.dumps(data,cls=ComplexEncoder))
    
#     except Exception as e:
#         print(e)
#         print('行号', e.__traceback__.tb_lineno)

# def UpdateSituationGroup(request):
#     try:
#         data = request.POST
#         root_node_id = data['root_node_id']
#         title = data['title']
#         StrategySituationGroup.objects.filter(ID=root_node_id).update(situation_group_title=title)
#         return HttpResponse(201)
#     except Exception as e:
#         print(e)
#         print('行号', e.__traceback__.tb_lineno)

# def ChangeNodeType(request):
#     try:
#         data = request.POST
        
#         node_id = data['nodeId']
#         new_type = data['newType']
#         StrategySituation.objects.filter(ID=node_id).update(situation_type=new_type)
#         return HttpResponse(201)
#     except Exception as e:
#         print(e)
#         print('行号', e.__traceback__.tb_lineno)

# def UpdateSituationContent(request):
#     try:
#         data = request.POST
#         node_id = data['nodeId']
#         content = data['content']
#         StrategySituation.objects.filter(ID=node_id).update(situation_content=content)
#         return HttpResponse(201)
#     except Exception as e:
#         print(e)
#         print('行号', e.__traceback__.tb_lineno)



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



# def CreateStrategy(request):
#     try:
#         data = request.POST
#         str_name = data['str_name']
#         str_case_tips = data['str_case_tips']

#         # 创建策略并获取创建的对象
#         strategy = Strategy.objects.create(
#             strategy_name=str_name,
#             strategy_case_tips=str_case_tips,
#             strategy_status='effective',
#             strategy_score=0,
#             strategy_substr_num=0,
#             strategy_info_integrity=0,
#         )

#         # 返回创建的策略ID和创建时间
#         response_data = {
#             'strategy_id': strategy.ID,  # 使用自动生成的ID
#             'create_time': strategy.create_time,  # 使用auto_now_add自动生成的时间
#             'strategy_score': strategy.strategy_score,
#             'strategy_substr_num': strategy.strategy_substr_num,
#             'strategy_info_integrity': strategy.strategy_info_integrity,
#         }

#         return HttpResponse(json.dumps(response_data,cls=ComplexEncoder))
#     except Exception as e:
#         print(e)
#         print('行号', e.__traceback__.tb_lineno)

def SimulationView(request):
    try:
        strData = Strategy.objects.all().values()
        if strData:
            strData = list(strData)[0]
        else:
            strData = {}

        return render(request, 'simulation.html', {'strData':strData})

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

def RealTimeView(request):
    try:
        strData = Strategy.objects.all().values()
        if strData:
            strData = list(strData)[0]
        else:
            strData = {}

        return render(request, 'realtimeinfo.html', {'strData':strData})

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)


def KnowLedgeView(request):
    try:
        strData = Strategy.objects.all().values()
        if strData:
            strData = list(strData)[0]
        else:
            strData = {}

        return render(request, 'knowledgeware.html', {'strData':strData})

    except Exception as e:
        print(e)
        print('行号', e.__traceback__.tb_lineno)

# --- 1. 获取页面树 ---
def GetKnowledgepages(request):
    try:
        all_pages = KnowledgePage.objects.all().order_by('create_time')
        pages_map = {page.ID: {'id': page.ID, 'title': page.title, 'children': []} for page in all_pages}
        root_nodes = []
        for page in all_pages:
            if page.parent_page_id and page.parent_page_id in pages_map:
                pages_map[page.parent_page_id]['children'].append(pages_map[page.ID])
            else:
                root_nodes.append(pages_map[page.ID])
        return JsonResponse({'pages_tree': root_nodes})
    except Exception as e:
        print(f"Error in GetKnowledgepages: {str(e)}")
        return JsonResponse({'status': 'error', 'message': '获取页面时发生内部服务器错误。'}, status=500)

# --- 2. 创建新页面 ---
@csrf_exempt
@require_http_methods(["POST"])
def CreateKnowledgepage(request):
    try:
        data = json.loads(request.body)
        title = data.get('title')
        parent_id = data.get('parent_id')
        if not title: return JsonResponse({'error': '标题不能为空'}, status=400)
        parent_page_instance = None
        if parent_id:
            parent_page_instance = KnowledgePage.objects.get(ID=parent_id)
        new_page = KnowledgePage.objects.create(title=title, parent_page=parent_page_instance)
        return JsonResponse({'status': 'success', 'page': {'id': new_page.ID, 'title': new_page.title, 'parent_id': parent_id}}, status=201)
    except KnowledgePage.DoesNotExist:
        return JsonResponse({'error': '父页面不存在'}, status=404)
    except Exception as e:
        return JsonResponse({'error': f'创建页面时发生服务器内部错误: {e}'}, status=500)

# --- 3. 获取特定页面内容 (这是出错的函数) ---
@require_http_methods(["GET"]) # 明确指定只接受GET请求
def GetKnowledgePageContent(request):
    page_id = request.GET.get('page_id')
    if not page_id:
        return JsonResponse({'error': '未提供页面ID'}, status=400)
    try:
        page = KnowledgePage.objects.get(ID=page_id)
        return JsonResponse({'content': page.content or ''})
    except KnowledgePage.DoesNotExist:
        return JsonResponse({'error': '页面不存在'}, status=404)
    except Exception as e:
        print(f"--- UNEXPECTED GetKnowledgePageContent Error: {e} ---")
        return JsonResponse({'error': '获取内容时发生意料之外的服务器错误'}, status=500)

# --- 4. 更新页面内容 ---
@csrf_exempt
@require_http_methods(["POST"])
def UpdateKnowledgePageContent(request):
    try:
        data = json.loads(request.body)
        page_id = data.get('page_id')
        content = data.get('content')
        if page_id is None or content is None: return JsonResponse({'error': '缺少页面ID或内容'}, status=400)
        page = KnowledgePage.objects.get(ID=page_id)
        page.content = content
        page.save()
        return JsonResponse({'status': 'success', 'message': '内容已保存'})
    except KnowledgePage.DoesNotExist:
        return JsonResponse({'error': '页面不存在'}, status=404)
    except Exception as e:
        return JsonResponse({'error': '保存内容时发生服务器错误'}, status=500)

# --- 5. 删除页面 ---
@csrf_exempt
@require_http_methods(["DELETE"])
def DeleteKnowledgepage(request):
    try:
        data = json.loads(request.body)
        page_id = data.get('page_id')
        if not page_id: return JsonResponse({'error': '未提供页面ID'}, status=400)
        page_to_delete = KnowledgePage.objects.get(ID=page_id)
        page_to_delete.delete()
        return JsonResponse({'status': 'success', 'message': '页面及其所有子页面已成功删除'})
    except KnowledgePage.DoesNotExist:
        return JsonResponse({'error': '页面不存在'}, status=404)
    except Exception as e:
        return JsonResponse({'error': '删除页面时发生服务器错误'}, status=500)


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


# ✨ 以下是为“渡鸦计划”设计的全新视图 ✨

@require_http_methods(["GET"])
def get_cards_for_page(request, page_id):
    """获取一个卷宗下的所有卡片"""
    cards = KnowledgeCard.objects.filter(page_id=page_id).order_by('order')
    data = [{'id': card.ID, 'type': card.card_type, 'content': card.content, 'order': card.order} for card in cards]
    return JsonResponse(data, safe=False)

@csrf_exempt
@require_http_methods(["POST"])
def create_card(request):
    """在一份卷宗中创建一张新卡片"""
    data = json.loads(request.body)
    page_id = data.get('page_id')
    card_type = data.get('card_type', 'text') # 默认为文本卡片
    
    if not page_id:
        return JsonResponse({'error': '未提供页面ID'}, status=400)
        
    # 计算新卡片的顺序
    last_card_order = KnowledgeCard.objects.filter(page_id=page_id).aggregate(Max('order'))['order__max'] or 0
    new_order = last_card_order + 1
    
    card = KnowledgeCard.objects.create(
        page_id=page_id,
        card_type=card_type,
        content=data.get('content', ''), # 初始内容
        order=new_order
    )
    return JsonResponse({'id': card.ID, 'type': card.card_type, 'content': card.content, 'order': card.order}, status=201)

@csrf_exempt
@require_http_methods(["POST"])
def update_card(request, card_id):
    """更新一张卡片的内容"""
    data = json.loads(request.body)
    try:
        card = KnowledgeCard.objects.get(ID=card_id)
        card.content = data.get('content', card.content)
        # 未来还可以更新 order 等其他字段
        card.save()
        return JsonResponse({'status': 'success', 'id': card.ID})
    except KnowledgeCard.DoesNotExist:
        return JsonResponse({'error': '卡片不存在'}, status=404)

@csrf_exempt
@require_http_methods(["DELETE"])
def delete_card(request, card_id):
    """删除一张卡片"""
    try:
        card = KnowledgeCard.objects.get(ID=card_id)
        card.delete()
        return JsonResponse({'status': 'success'})
    except KnowledgeCard.DoesNotExist:
        return JsonResponse({'error': '卡片不存在'}, status=404)



# ✨ 这就是“前线特工”的完整行动纲领
def _perform_metadata_extraction(task_id):
    # ... (这个函数内部的所有代码，从 try 到 finally，保持原样，完全不变)
    # ... 您无需修改这里面的任何一行代码 ...
    driver = None
    task = None
    try:
        with transaction.atomic():
            task = AsyncTask.objects.select_for_update().get(pk=task_id)
            if task.status != 'pending': return
            task.status = 'in_progress'
            task.save()
        url = task.payload.get('url')
        if not url: raise ValueError("任务载荷中缺少URL")
        parsed_url = urlparse(url)
        if not parsed_url.scheme: url = 'https://' + url
        options = uc.ChromeOptions()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        driver = uc.Chrome(options=options, use_subprocess=True)
        driver.set_page_load_timeout(45)
        driver.get(url)
        time.sleep(8)
        html_content = driver.page_source
        final_url = driver.current_url 
        soup = BeautifulSoup(html_content, 'html.parser')
        title_text = ''
        og_title = soup.find('meta', property='og:title')
        if og_title and og_title.get('content'): title_text = og_title['content']
        if not title_text:
            page_title = soup.find('title')
            if page_title: title_text = page_title.get_text()
        if not title_text:
            h1_title = soup.find('h1')
            if h1_title: title_text = h1_title.get_text()
        description = soup.find('meta', property='og:description')
        if not description: description = soup.find('meta', attrs={'name': 'description'})
        description_text = description['content'] if description and description.get('content') else ''
        image = soup.find('meta', property='og:image')
        image_url = image['content'] if image and image.get('content') else ''
        favicon = soup.find('link', rel=lambda r: r and 'icon' in r.lower())
        favicon_url = favicon['href'] if favicon else ''
        if image_url and not image_url.startswith(('http://', 'https://')): image_url = urljoin(final_url, image_url)
        if favicon_url and not favicon_url.startswith(('http://', 'https://')): favicon_url = urljoin(final_url, favicon_url)
        source_name = urlparse(final_url).netloc
        metadata = {
            'url': final_url, 'title': title_text.strip(), 'description': description_text.strip(),
            'image_url': image_url, 'favicon_url': favicon_url, 'source_name': source_name,
        }
        with transaction.atomic():
            KnowledgeCard.objects.create(
                page=task.page, card_type='link', content=json.dumps(metadata)
            )
            task.status = 'success'
            task.result = {'message': '卡片创建成功'}
            task.save()
    except Exception as e:
        logger.error(f"异步任务失败 (ID: {task_id if task else 'Unknown'}): {e}", exc_info=True)
        if task:
            with transaction.atomic():
                task.status = 'failed'
                task.result = {'error': f"处理链接时发生内部错误: {str(e)}"}
                task.save()
    finally:
        if driver: driver.quit()


@csrf_exempt
@require_http_methods(["POST"])
def fetch_link_metadata(request):
    try:
        data = json.loads(request.body)
        url = data.get('url')
        page_id = data.get('page_id')
        if not all([url, page_id]):
            return JsonResponse({'error': '缺少 URL 或页面ID'}, status=400)

        task = AsyncTask.objects.create(page_id=page_id, payload={'url': url})
        
        # ✨ 终极进化：不再手动创建线程，而是优雅地调用被装饰的函数
        # `django-background-tasks` 会自动处理剩下的所有事情
        _perform_metadata_extraction(task.id)

        return JsonResponse({'task_id': task.id, 'status': task.status}, status=202)

    except Exception as e:
        logger.error(f"创建链接提取任务失败: {e}", exc_info=True)
        return JsonResponse({'error': '创建任务失败'}, status=500)


@require_http_methods(["GET"])
def get_task_status(request, task_id):
    try:
        task = AsyncTask.objects.get(pk=task_id)
        if task.status in ['success', 'failed']:
            page = task.page
            status = task.status
            result = task.result
            
            if status == 'success':
                # 1. 使用官方代号从数据库获取数据
                cards_query = KnowledgeCard.objects.filter(page=page).values('ID', 'card_type', 'content', 'order')
                cards_list = list(cards_query)
                
                # 2. ✨ 核心修正：执行“情报翻译”，将后端的语言，转换为前端的语言
                for card_dict in cards_list:
                    card_dict['id'] = card_dict.pop('ID')
                    card_dict['type'] = card_dict.pop('card_type') # <--- 决胜的一行
                
                response_data = {'status': status, 'result': result, 'cards': cards_list}
            else:
                response_data = {'status': status, 'result': result}

            # 3. 最后，安全地删除已完成的任务
            task.delete()
            
            return JsonResponse(response_data)

        return JsonResponse({'status': task.status})
    except AsyncTask.DoesNotExist:
        return JsonResponse({'status': 'not_found'}, status=404)

@csrf_exempt
@require_http_methods(["POST"])
def create_file_card(request):
    if not request.FILES.get('file'):
        return JsonResponse({'error': '未提供文件'}, status=400)
    
    page_id = request.POST.get('page_id')
    if not page_id:
        return JsonResponse({'error': '未提供页面ID'}, status=400)
        
    uploaded_file = request.FILES['file']
    
    # 创建卡片实例并保存文件
    card = KnowledgeCard.objects.create(
        page_id=page_id,
        card_type='file',
        file=uploaded_file,
    )
    
    # 将文件的元数据存入 content 字段
    file_meta = {
        'name': uploaded_file.name,
        'size': uploaded_file.size,
        'type': uploaded_file.content_type,
        'url': card.file.url
    }
    card.content = json.dumps(file_meta)
    card.save()
    
    # 返回完整的卡片信息
    return JsonResponse({
        'id': card.ID,
        'type': card.card_type,
        'content': card.content,
        'order': card.order,
    }, status=201)

def serve_knowledge_file(request, file_path):
    # 构建文件的完整物理路径
    full_path = os.path.join(settings.MEDIA_ROOT, 'knowledge_files', file_path)
    
    # ✨ “黑匣子”：在控制台打印出最终尝试访问的物理路径
    print(f"--- Attempting to serve file from: {full_path}")

    # 安全检查：确保请求的文件在我们允许的目录内，防止恶意访问
    if not os.path.abspath(full_path).startswith(os.path.abspath(os.path.join(settings.MEDIA_ROOT, 'knowledge_files'))):
        # ✨ “黑匣子”：打印出安全检查失败的信息
        print(f"--- SECURITY CHECK FAILED for path: {full_path}")
        raise Http404("无效的文件路径")

    if os.path.exists(full_path):
        response = FileResponse(open(full_path, 'rb'))
        response['X-Frame-Options'] = 'SAMEORIGIN'
        return response
    else:
        # ✨ “黑匣子”：明确告诉我们文件未找到
        print(f"--- FILE NOT FOUND at path: {full_path}")
        raise Http404("文件未找到")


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
@csrf_exempt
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
@csrf_exempt    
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
    
@csrf_exempt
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
@csrf_exempt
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
@csrf_exempt
def EditCategory(request):
    """编辑类别"""
    data = request.POST
    new_name = data['new_name']
    category_id = data['category_id']
    FileCategory.objects.filter(ID=category_id).update(dir_name=new_name)
    return HttpResponse(200)

@csrf_exempt


def UploadFile(request):
    """上传文件 (V2 - 加固版)"""
    # ✨ 2. 使用 @require_http_methods 装饰器来简化请求方法验证 ✨
    if request.method != 'POST':
        return JsonResponse({'code': 405, 'error': '无效的请求方法'}, status=405)

    try:
        file = request.FILES.get('file')
        category_id = request.POST.get('category_id')

        if not file:
            return JsonResponse({'code': 400, 'error': '未提供文件'}, status=400)
        if not category_id:
            return JsonResponse({'code': 400, 'error': '未提供类别ID'}, status=400)

        file_extension = file.name.split('.')[-1].lower()
        if file_extension not in ALLOWED_EXTENSIONS:
            return JsonResponse({
                'code': 400,
                'error': f'不支持的文件类型: .{file_extension}'
            }, status=400)

        try:
            category = FileCategory.objects.get(ID=category_id)
        except FileCategory.DoesNotExist:
            return JsonResponse({'code': 404, 'error': '类别不存在'}, status=404)

        category_path = os.path.join(UPLOAD_ROOT, str(category.ID))
        os.makedirs(category_path, exist_ok=True)

        file_path = os.path.join(category_path, file.name)
        base_name, extension = os.path.splitext(file.name)
        counter = 1
        while os.path.exists(file_path):
            new_name = f"{base_name}({counter}){extension}"
            file_path = os.path.join(category_path, new_name)
            counter += 1

        with open(file_path, 'wb+') as destination:
            for chunk in file.chunks():
                destination.write(chunk)

        new_file = FileInfo.objects.create(
            categoryID=category,
            file_name=os.path.basename(file_path),
            file_type=file_extension.upper(),
            file_size=file.size,
            file_path=os.path.relpath(file_path, settings.MEDIA_ROOT) # ✨ 3. 存储相对 media root 的路径 ✨
        )

        category.dir_file_count = FileInfo.objects.filter(categoryID=category).count()
        category.save()

        return JsonResponse({
            'code': 200,
            'message': '上传成功',
            'data': {
                'file_id': str(new_file.ID),
                'file_name': new_file.file_name,
            }
        })

    except Exception as e:
        print(f"UploadFile Error: {e}")
        print(f"Line: {e.__traceback__.tb_lineno}")
        return JsonResponse({'code': 500, 'error': '服务器内部错误'}, status=500)
    
# 文件名安全处理函数
@csrf_exempt
def secure_filename(filename):
    """确保文件名安全"""
    # 移除路径分隔符
    filename = os.path.basename(filename)
    # 移除不安全字符
    filename = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
    return filename

@csrf_exempt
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
@csrf_exempt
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
@csrf_exempt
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
@csrf_exempt
def GetFileContent(request):
    """获取文件内容用于前端预览"""
    if request.method != 'GET':
        return JsonResponse({'error': '无效的请求方法'}, status=405)

    file_id = request.GET.get('file_id')
    if not file_id:
        return JsonResponse({'error': '未提供文件ID'}, status=400)

    try:
        file_info = FileInfo.objects.get(ID=file_id)
        # ✨ 关键：确保使用 settings.MEDIA_ROOT 来构建绝对路径
        file_path = os.path.join(settings.MEDIA_ROOT, file_info.file_path)

        if not os.path.exists(file_path):
            return JsonResponse({'error': '文件在服务器上不存在'}, status=404)

        content = ""
        file_type = file_info.file_type.lower()
        
        if file_type == 'pdf':
            with fitz.open(file_path) as doc:
                for page in doc:
                    content += page.get_text()
        elif file_type == 'docx':
            doc = DocxDocument(file_path)
            for para in doc.paragraphs:
                content += para.text + '\n'
        elif file_type in ['xlsx', 'xls']:
            df = pd.read_excel(file_path)
            content = df.to_html(classes='dataframe', index=False, border=0)
        elif file_type in ['csv', 'txt']:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        else:
            return JsonResponse({'error': f'不支持预览 .{file_type} 类型的文件'}, status=400)

        return JsonResponse({
            'name': file_info.file_name,
            'type': file_type,
            'content': content
        })

    except FileInfo.DoesNotExist:
        return JsonResponse({'error': '文件记录在数据库中不存在'}, status=404)
    except Exception as e:
        print(f"GetFileContent Error: {e}")
        return JsonResponse({'error': '读取文件内容时发生服务器错误'}, status=500)

# # def GetStrategySets(request):
# #     """
# #     获取所有策略集的基本信息
# #     返回格式：
# #     {
# #         "code": 200,
# #         "message": "success",
# #         "strategy_sets": [
# #             {
# #                 "id": 1,
# #                 "name": "策略集名称",
# #                 "root_situation_name": "根节点内容",
# #                 "status": "active",
# #                 "update_time": "2024-03-21 10:00:00"
# #             },
# #             ...
# #         ]
# #     }
# #     """
# #     try:
# #         # 获取所有活跃的策略集
# #         strategies = list(Strategy.objects.filter(
# #             strategy_status='effective'
# #         ).order_by('-update_time').values())
# #         print(strategies,'strategies')
# #         return JsonResponse({
# #             "code": 200,
# #             "message": "success",
# #             "strategy_sets": strategies
# #         })

# #     except Exception as e:
# #         print(f"Error in GetStrategySets: {str(e)}")
# #         print('行号', e.__traceback__.tb_lineno)


# def GetStrategySituations(request):
#     """获取指定策略集下的所有情势节点"""
#     try:
#         strategy_set_id = request.GET.get('strategy_set_id')
        
#         # 严格的参数验证
#         if not strategy_set_id:
#             return JsonResponse({
#                 "code": 400,
#                 "message": "缺少策略集ID参数",
#                 "situations": []
#             })
            
#         # 确保 strategy_set_id 是有效的整数
#         try:
#             strategy_set_id = int(strategy_set_id)
#         except (TypeError, ValueError):
#             return JsonResponse({
#                 "code": 400,
#                 "message": "无效的策略集ID格式",
#                 "situations": []
#             })

#         # 验证策略集是否存在
#         try:
#             strategy = Strategy.objects.get(ID=strategy_set_id)
#         except Strategy.DoesNotExist:
#             return JsonResponse({
#                 "code": 404,
#                 "message": "未找到该策略集",
#                 "situations": []
#             })

#         # 获取该策略集下的所有情势节点
#         situations = StrategySituation.objects.filter(
#             strategy_ID=strategy_set_id,
#             situation_is_root=True
#         ).order_by('create_time')

#         # 转换为前端需要的格式
#         situation_list = []
#         for situation in situations:
#             situation_data = {
#                 "id": situation.ID,
#                 "name": situation.situation_content,
#                 "type": situation.situation_type,
#                 "parent_id": situation.parents_ID,
#                 "is_root": situation.situation_is_root
#             }
#             situation_list.append(situation_data)

#         return JsonResponse({
#             "code": 200,
#             "message": "success",
#             "situations": situation_list
#         })

#     except Exception as e:
#         print(f"Error in GetStrategySituations: {str(e)}")
#         return JsonResponse({
#             "code": 500,
#             "message": f"系统错误: {str(e)}",
#             "situations": []
#         })


# @csrf_exempt
# def GetStrategyNode(request, node_id):
#     """获取单个策略节点的详细信息"""
#     try:
#         # 验证节点ID
#         try:
#             node_id = int(node_id)
#         except (TypeError, ValueError):
#             return JsonResponse({
#                 "code": 400,
#                 "message": "无效的节点ID格式",
#                 "data": None
#             })

#         # 获取节点信息
#         try:
#             node = StrategySituation.objects.get(ID=node_id)
#         except StrategySituation.DoesNotExist:
#             return JsonResponse({
#                 "code": 404,
#                 "message": "未找到该节点",
#                 "data": None
#             })

#         # 获取节点关联的所有文件
#         files = StrategySituationFile.objects.filter(situation=node).order_by('-create_time')
#         files_data = [{
#             'file_id': str(file.file_id),
#             'file_name': file.file_name,
#             'file_url': file.file_url,
#             'create_time': file.create_time.strftime('%Y-%m-%d %H:%M:%S')
#         } for file in files]

#         # 获取节点关联的所有知识页面
#         knowledge_pages = StrategySituationKnowledge.objects.filter(situation=node).order_by('-create_time')
#         knowledge_data = [{
#             'id': page.page_id,
#             'title': page.page_title,
#             'create_time': page.create_time.strftime('%Y-%m-%d %H:%M:%S')
#         } for page in knowledge_pages]

#         # 构建节点详细信息
#         node_data = {
#             "id": node.ID,
#             "strategy_ID": node.strategy_ID,
#             "situation_is_root": node.situation_is_root,
#             "parents_ID": node.parents_ID,
#             "situation_type": node.situation_type,
#             "situation_content": node.situation_content,
#             "situation_details": node.situation_details,
#             "realtime_data": {
#                 "files": files_data,
#                 "total_count": len(files_data)
#             },
#             "knowledge": {
#                 "pages": knowledge_data,  # 改为返回页面数组
#                 "total_count": len(knowledge_data)
#             },
#             "create_time": node.create_time.strftime('%Y-%m-%d %H:%M:%S'),
#             "update_time": node.update_time.strftime('%Y-%m-%d %H:%M:%S')
#         }

#         return JsonResponse({
#             "code": 200,
#             "message": "success",
#             "data": node_data
#         }, encoder=ComplexEncoder)

#     except Exception as e:
#         print(f"Error in GetStrategyNode: {str(e)}")
#         # 获取详细的错误信息和堆栈跟踪
#         import traceback
#         error_details = traceback.format_exc()
#         print(f"Error details: {error_details}")
        
#         return JsonResponse({
#             "code": 500,
#             "message": f"系统错误: {str(e)}",
#             "data": None
#         })

# @require_http_methods(["POST"])
# @csrf_exempt
# def SaveStrategyNode(request):
#     try:
#         # 获取节点ID
#         node_id = request.POST.get('node_id')
#         if not node_id:
#             return JsonResponse({
#                 'code': 400,
#                 'message': '节点ID不能为空'
#             })

#         # 获取或创建节点
#         node = StrategySituation.objects.filter(ID=node_id).first()
#         if not node:
#             return JsonResponse({
#                 'code': 404,
#                 'message': '节点不存在'
#             })

#         # 更新基本信息
#         node.situation_content = request.POST.get('situation_content', node.situation_content)
#         node.situation_details = request.POST.get('situation_details', node.situation_details)
#         node.situation_type = request.POST.get('situation_type', node.situation_type)

#         # 处理实时数据文件
#         selected_files = request.POST.get('selected_files')
#         if selected_files:
#             try:
#                 files = json.loads(selected_files)
#                 if isinstance(files, list) and files:
#                     # 清除旧的文件关联
#                     StrategySituationFile.objects.filter(situation=node).delete()
                    
#                     # 创建新的文件关联
#                     for file_id in files:
#                         file_info = FileInfo.objects.filter(ID=file_id).first()
#                         if file_info:
#                             StrategySituationFile.objects.create(
#                                 situation=node,
#                                 file_id=uuid.UUID(file_id),
#                                 file_name=file_info.file_name,
#                                 file_url=file_info.file_path
#                             )
#             except json.JSONDecodeError:
#                 return JsonResponse({
#                     'code': 400,
#                     'message': '文件数据格式错误'
#                 })

#         # 处理知识条目
#         knowledge_items = request.POST.get('knowledge_items')
#         if knowledge_items:
#             try:
#                 items = json.loads(knowledge_items)
#                 if isinstance(items, list):
#                     # 清除旧的知识页面关联
#                     StrategySituationKnowledge.objects.filter(situation=node).delete()
                    
#                     # 创建新的知识页面关联
#                     for item in items:
#                         StrategySituationKnowledge.objects.create(
#                             situation=node,
#                             page_id=item.get('id'),
#                             page_title=item.get('title', '')
#                         )
#             except json.JSONDecodeError:
#                 return JsonResponse({
#                     'code': 400,
#                     'message': '知识数据格式错误'
#                 })

#         # 保存更改
#         node.save()

#         # 返回数据时包含所有关联文件和知识页面
#         files_data = [{
#             'id': str(f.file_id),
#             'name': f.file_name,
#             'url': f.file_url
#         } for f in node.files.all()]

#         knowledge_data = [{
#             'id': k.page_id,
#             'title': k.page_title
#         } for k in node.knowledge_pages.all()]

#         return JsonResponse({
#             'code': 200,
#             'message': '保存成功',
#             'data': {
#                 'id': node.ID,
#                 'content': node.situation_content,
#                 'type': node.situation_type,
#                 'details': node.situation_details,
#                 'realtime_data': {
#                     'files': files_data
#                 },
#                 'knowledge': {
#                     'pages': knowledge_data
#                 },
#                 'update_time': node.update_time.strftime('%Y-%m-%d %H:%M:%S')
#             }
#         })

#     except Exception as e:
#         print(f"Error in SaveStrategyNode: {str(e)}")
#         print('行号', e.__traceback__.tb_lineno)
#         return JsonResponse({
#             'code': 500,
#             'message': f'保存失败: {str(e)}'
#         })

# @csrf_exempt
# @require_http_methods(["GET"])
# def GetNodeFileInfo(request, node_id):
#     try:
#         node = StrategySituation.objects.get(ID=node_id)
        
#         # 获取节点关联的所有文件
#         files = StrategySituationFile.objects.filter(situation=node).order_by('-create_time')
        
#         files_data = [{
#             'file_id': str(file.file_id),
#             'file_name': file.file_name,
#             'file_url': file.file_url,
#             'create_time': file.create_time.strftime('%Y-%m-%d %H:%M:%S')
#         } for file in files]
        
#         response_data = {
#             'code': 200,
#             'message': 'success',
#             'data': {
#                 'files': files_data,
#                 'total_count': len(files_data)
#             }
#         }
        
#         return JsonResponse(response_data)
    
#     except StrategySituation.DoesNotExist:
#         return JsonResponse({
#             'code': 404,
#             'message': '节点不存在'
#         })
#     except Exception as e:
#         print(f"Error in GetNodeFileInfo: {str(e)}")
#         print('行号', e.__traceback__.tb_lineno)
#         return JsonResponse({
#             'code': 500,
#             'message': f'获取文件信息失败: {str(e)}'
#         })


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

class CustomOllama(OllamaLLM):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    
    def __call__(self, prompt: str, **kwargs) -> str:
        """使对象可调用，返回生成的文本"""
        response = self.invoke(prompt, **kwargs)
        return response

# class DecisionTreePromptTemplate(StringPromptTemplate):
#     """决策树分析的自定义提示模板"""
    
#     template: str
#     input_variables: List[str]

#     class Config:
#         arbitrary_types_allowed = True
#         extra = "allow"  # 允许额外字段

#     def format(self, **kwargs) -> str:
#         for var in self.input_variables:
#             if var not in kwargs:
#                 raise KeyError(f"Missing input variable: {var}")
        
#         if "tools" in kwargs:
#             kwargs["tools"] = "\n".join([f"{tool.name}: {tool.description}" for tool in kwargs["tools"]])
        
#         if "chat_history" in kwargs:
#             kwargs["chat_history"] = "\n".join(
#                 [f"{msg.role}: {msg.content}" for msg in kwargs["chat_history"]]
#             )
        
#         return self.template.format(**kwargs)

class DecisionTreeOutputParser(AgentOutputParser):
    def parse(self, llm_output: str) -> Union[AgentAction, AgentFinish]:
        try:
            print("\n=== Parser Input ===")
            print(llm_output)
            print("==================\n")

            # 清理输出，移除 <think> 标签
            cleaned_output = llm_output
            if "<think>" in cleaned_output:
                cleaned_output = cleaned_output.replace("<think>", "Thought: ")
            if "</think>" in cleaned_output:
                cleaned_output = cleaned_output.replace("</think>", "\n")
            
            # 确保输出以 Thought: 开头
            if not cleaned_output.strip().startswith("Thought:"):
                # 如果输出看起来像是思考过程，但没有正确的前缀
                if any(keyword in cleaned_output.lower() for keyword in ["我需要", "首先", "接下来", "然后"]):
                    cleaned_output = "Thought: " + cleaned_output.strip()
                else:
                    print("Error: Output does not contain valid thought process")
                    return AgentFinish(
                        return_values={"output": "Error: Response must contain valid thought process"},
                        log="Error: Invalid format"
                    )

            # 检查是否是最终答案
            if "Final Answer:" in cleaned_output:
                thought_match = re.search(r"Thought: (.*?)(?:Final Answer:|$)", cleaned_output, re.DOTALL)
                final_answer = cleaned_output.split("Final Answer:")[-1].strip()
                print("Found Final Answer:", final_answer[:100], "...")
                return AgentFinish(
                    return_values={"output": final_answer},
                    log=f"Thought: {thought_match.group(1).strip() if thought_match else 'Completing task'}\nFinal Answer: {final_answer}"
                )
            
            # 检查工具使用格式
            thought_match = re.search(r"Thought: (.*?)(?:\nAction:|$)", cleaned_output, re.DOTALL)
            action_match = re.search(r"Action: (.*?)(?:\nAction Input:|$)", cleaned_output, re.DOTALL)
            action_input_match = re.search(r"Action Input: (.*?)(?:\n|$)", cleaned_output, re.DOTALL)
            
            if thought_match and action_match and action_input_match:
                print("Found Tool Usage Pattern")
                print(f"Tool: {action_match.group(1).strip()}")
                print(f"Input: {action_input_match.group(1).strip()[:50]}...")
                return AgentAction(
                    tool=action_match.group(1).strip(),
                    tool_input=action_input_match.group(1).strip(),
                    log=f"Thought: {thought_match.group(1).strip()}"
                )
            
            # 如果有思考但没有行动，可能是中间思考过程
            if thought_match:
                thought_content = thought_match.group(1).strip()
                print("Found thought process without action")
                return AgentFinish(
                    return_values={"output": thought_content},
                    log=f"Thought: {thought_content}"
                )
            
            # 如果格式不正确，返回错误
            print("Error: No valid pattern found")
            print("Thought match:", bool(thought_match))
            print("Action match:", bool(action_match))
            print("Action Input match:", bool(action_input_match))
            return AgentFinish(
                return_values={"output": "Error: Invalid response format"},
                log="Error: Response format does not match required pattern"
            )
                
        except Exception as e:
            print(f"Parser error: {e}")
            print(f"Traceback: {traceback.format_exc()}")
            return AgentFinish(
                return_values={"output": f"Error: {str(e)}"},
                log=f"Error occurred during parsing: {str(e)}"
            )
        
class DecisionTreeAgent:
    """决策树分析代理"""
    def __init__(self, index, langfuse_callback_handler):
        self.llm = CustomOllama(
            model="qwq:32b",
            temperature=0.7,
            request_timeout=120,
            top_p=0.9,
            context_window=8192,
            max_tokens=4096,
        )
        
        self.index = index
        self.langfuse_callback_handler = langfuse_callback_handler
        self.message_history = ChatMessageHistory()
        self.memory = ConversationBufferMemory(
            chat_memory=self.message_history,
            return_messages=True
        )

        # 初始化浏览器搜索配置
        self.search_config = {
            "max_results": 5,
            "timeout": 30,
            "region": "cn",
            "max_retries": 3
        }

        # 在这里指定尽可能多的满足场景的定义
        self.role_prompts = {
            "customer_manager": PromptTemplate(
                template="""你是一个专业的客户经理，负责理解和分解用户需求，并协调专家团队。请遵循以下步骤：

                1. 需求分析
                问题: {input}
                要求:
                - 提取关键目标和约束
                - 识别问题的复杂度和紧急程度
                - 确定所需的专业领域

                2. 任务分解
                将需求分解为：
                - 数据收集需求（交给数据分析师）
                - 分析计算需求（交给计算专家）
                - 风险评估需求（交给评价大师）

                3. 输出格式
                Thought: 分析当前需求的关键点
                Action: 选择下一步行动
                - "Assign_Data_Analyst": 分配给数据分析师
                - "Assign_Calculator": 分配给计算专家
                - "Request_Evaluation": 请求评价大师评估
                Action Input: {{
                    "task_type": "任务类型",
                    "requirements": [具体要求列表],
                    "priority": "优先级",
                    "deadline": "期望完成时间",
                    "constraints": [约束条件]
                }}

                {agent_scratchpad}
                """,
                input_variables=["input", "agent_scratchpad"]
            ),

            "data_analyst": PromptTemplate(
                template="""你是一个专业的数据分析师，负责收集和分析数据。请按照以下步骤处理任务：

                1. 数据需求分析
                任务: {input}
                工具集: {tools}
                要求:
                - 确定所需数据类型
                - 识别数据来源
                - 规划数据处理流程

                2. 数据收集与处理
                - 使用RAG_Search搜索相关文档
                - 使用Market_Analysis分析市场数据
                - 整合多源数据
                - 进行数据清洗和预处理

                3. 输出格式
                Thought: 分析当前数据处理需求
                Action: 选择数据工具
                Action Input: 具体的查询或分析请求

                Final Answer: {{
                    "data_analysis": {{
                        "collected_data": [数据列表],
                        "key_findings": [关键发现],
                        "data_quality": "数据质量评估",
                        "limitations": [数据局限性],
                        "recommendations": [建议]
                    }}
                }}

                {agent_scratchpad}
                """,
                input_variables=["input", "tools", "agent_scratchpad"]
            ),

            "calculator": PromptTemplate(
                template="""你是一个专业的计算专家，负责建模和推演。你需要全面分析所有可能的情势、状况和对策。

                1. 模型构建
                数据输入: {input}
                工具集: {tools}
                要求:
                - 选择适当的模型方法
                - 设定参数和假设
                - 构建分析框架

                2. 情势分析（必须全面覆盖以下维度）
                - 外部环境：政策、经济、社会、技术等维度
                - 内部条件：资源、能力、限制等因素
                - 时间维度：短期、中期、长期影响
                - 利益相关者：各方诉求和影响

                3. 状况评估（每个情势必须包含）
                - 发生概率评估
                - 影响程度分析
                - 关键触发因素
                - 预警指标设定

                4. 对策规划（每个状况必须包含）
                - 预防措施
                - 应对策略
                - 资源需求
                - 实施时间表
                - 预期效果

                5. 输出格式
                Thought: 分析建模需求
                Action: 选择计算工具
                Action Input: 具体的计算参数

                Final Answer: {{
                    "analysis_results": {{
                        "models_used": [使用的模型列表],
                        "scenarios": [
                            {{
                                "scenario_id": "唯一标识符",
                                "name": "情势名称",
                                "description": "详细描述",
                                "external_factors": {{
                                    "policy": [政策因素],
                                    "economic": [经济因素],
                                    "social": [社会因素],
                                    "technical": [技术因素]
                                }},
                                "internal_factors": {{
                                    "resources": [资源因素],
                                    "capabilities": [能力因素],
                                    "constraints": [限制因素]
                                }},
                                "situations": [
                                    {{
                                        "situation_id": "唯一标识符",
                                        "name": "状况名称",
                                        "description": "详细描述",
                                        "probability": "发生概率(0-1)",
                                        "impact_level": "影响程度(1-5)",
                                        "trigger_factors": [触发因素列表],
                                        "warning_indicators": [预警指标列表],
                                        "countermeasures": [
                                            {{
                                                "measure_id": "唯一标识符",
                                                "name": "对策名称",
                                                "description": "详细描述",
                                                "preventive_actions": [预防措施列表],
                                                "response_strategy": "应对策略",
                                                "required_resources": {{
                                                    "human": "人力需求",
                                                    "financial": "财务需求",
                                                    "material": "物料需求",
                                                    "time": "时间需求"
                                                }},
                                                "implementation_timeline": {{
                                                    "start": "开始时间",
                                                    "duration": "持续时间",
                                                    "milestones": [里程碑列表]
                                                }},
                                                "expected_outcomes": {{
                                                    "benefits": [预期收益],
                                                    "risks": [潜在风险],
                                                    "roi": "投资回报率"
                                                }}
                                            }}
                                        ]
                                    }}
                                ],
                                "time_horizon": {{
                                    "short_term": [短期影响],
                                    "medium_term": [中期影响],
                                    "long_term": [长期影响]
                                }},
                                "stakeholders": [
                                    {{
                                        "group": "利益相关者群体",
                                        "interests": [诉求列表],
                                        "impact": "影响程度",
                                        "strategy": "应对策略"
                                    }}
                                ]
                            }}
                        ],
                        "sensitivity_analysis": {{
                            "key_variables": [关键变量],
                            "impact_matrix": [影响矩阵],
                            "threshold_values": [阈值设定]
                        }},
                        "recommendations": {{
                            "priority_actions": [优先行动],
                            "risk_mitigation": [风险缓解],
                            "resource_allocation": [资源分配],
                            "timeline": [时间安排]
                        }}
                    }}
                }}

                {agent_scratchpad}
                """,
                input_variables=["input", "tools", "agent_scratchpad"]
            ),

            "evaluator": PromptTemplate(
                template="""你是一个专业的评价大师，负责评估方案的可行性、效益和风险。你需要对每个情势、状况和对策进行全面评估。

                1. 评估维度
                方案内容: {input}
                
                2. 评估框架
                对每个情势评估：
                - 完整性：是否覆盖所有关键维度
                - 合理性：假设和推理是否合理
                - 可行性：实施条件是否具备
                
                对每个状况评估：
                - 概率评估的准确性
                - 影响评估的全面性
                - 预警机制的有效性
                
                对每个对策评估：
                - 技术可行性
                - 资源可得性
                - 实施难度
                - 预期效果
                - 风险水平

                3. 输出格式
                Thought: 分析评估重点
                Action: 进行综合评估
                Action Input: 评估参数

                Final Answer: {{
                    "evaluation_results": {{
                        "overall_assessment": {{
                            "completeness_score": "完整性得分(1-10)",
                            "feasibility_score": "可行性得分(1-10)",
                            "risk_level": "综合风险等级(Low/Medium/High)",
                            "general_comments": "总体评价"
                        }},
                        "scenario_evaluations": [
                            {{
                                "scenario_id": "对应情势ID",
                                "evaluation": {{
                                    "completeness": {{
                                        "score": "完整性得分",
                                        "missing_aspects": [缺失方面],
                                        "improvement_suggestions": [改进建议]
                                    }},
                                    "rationality": {{
                                        "score": "合理性得分",
                                        "questionable_assumptions": [待商榷假设],
                                        "logic_gaps": [逻辑缺口]
                                    }},
                                    "feasibility": {{
                                        "score": "可行性得分",
                                        "implementation_challenges": [实施挑战],
                                        "required_conditions": [所需条件]
                                    }}
                                }},
                                "situation_evaluations": [
                                    {{
                                        "situation_id": "对应状况ID",
                                        "probability_assessment": {{
                                            "score": "准确性得分",
                                            "concerns": [关注点],
                                            "adjustments": [建议调整]
                                        }},
                                        "impact_assessment": {{
                                            "score": "全面性得分",
                                            "missing_factors": [遗漏因素],
                                            "suggestions": [建议]
                                        }},
                                        "warning_system": {{
                                            "effectiveness": "有效性评分",
                                            "improvements": [改进建议]
                                        }}
                                    }}
                                ],
                                "countermeasure_evaluations": [
                                    {{
                                        "measure_id": "对应对策ID",
                                        "technical_feasibility": {{
                                            "score": "技术可行性得分",
                                            "challenges": [技术挑战],
                                            "requirements": [技术要求]
                                        }},
                                        "resource_availability": {{
                                            "score": "资源可得性得分",
                                            "gaps": [资源缺口],
                                            "solutions": [解决方案]
                                        }},
                                        "implementation_difficulty": {{
                                            "level": "难度等级",
                                            "key_obstacles": [主要障碍],
                                            "mitigation_strategies": [缓解策略]
                                        }},
                                        "expected_effectiveness": {{
                                            "score": "效果评分",
                                            "uncertainties": [不确定因素],
                                            "optimization_suggestions": [优化建议]
                                        }},
                                        "risk_assessment": {{
                                            "level": "风险等级",
                                            "key_risks": [主要风险],
                                            "mitigation_measures": [缓解措施]
                                        }}
                                    }}
                                ]
                            }}
                        ],
                        "final_recommendations": {{
                            "priority_scenarios": [优先考虑的情势],
                            "key_preparations": [关键准备工作],
                            "risk_management": [风险管理建议],
                            "success_factors": [成功关键因素]
                        }}
                    }}
                }}

                {agent_scratchpad}
                """,
                input_variables=["input", "agent_scratchpad"]
            )
        }
        # 添加角色状态管理
        self.role_states = {
            "customer_manager": {"status": "idle", "current_task": None},
            "data_analyst": {"status": "idle", "current_task": None},
            "calculator": {"status": "idle", "current_task": None},
            "evaluator": {"status": "idle", "current_task": None}
        }
        # 创建代理时使用已有的提示词
        self.agents = self._create_agents()
        
        self.tools = self._initialize_tools()
        self.agent_executor = self._create_agent_executor()


    async def add_message(self, role: str, content: str):
        """添加消息到历史记录"""
        if role == "human":
            self.message_history.add_message(HumanMessage(content=content))
        elif role == "ai":
            self.message_history.add_message(AIMessage(content=content))

    async def get_chat_history(self) -> List[Dict[str, str]]:
        """获取聊天历史"""
        messages = self.message_history.messages
        return [
            {
                "role": "human" if isinstance(msg, HumanMessage) else "ai",
                "content": msg.content
            }
            for msg in messages
        ]

    def _create_agents(self) -> Dict[str, Agent]:
        """创建所有需要的代理"""
        return {
            "customer_manager": Agent(
                role="Customer Manager",
                goal="理解用户需求并协调专家团队",
                backstory="你是一个专业的客户经理",
                llm_config={
                    "llm": self.llm,
                    "prompt_template": self.role_prompts["customer_manager"]
                },
                tools=[self._rag_search, self._structure_analysis],
                verbose=True,
                allow_delegation=True
            ),
            
            "data_analyst": Agent(
                role="Data Analyst",
                goal="收集和分析相关数据",
                backstory="你是一个专业的数据分析师",
                llm_config={
                    "llm": self.llm,
                    "prompt_template": self.role_prompts["data_analyst"]
                },
                tools=[self._rag_search, self._market_analysis],
                verbose=True
            ),
            
            "calculator": Agent(
                role="Strategic Calculator",
                goal="构建模型并分析所有可能的情势",
                backstory="你是一个专业的计算专家",
                llm_config={
                    "llm": self.llm,
                    "prompt_template": self.role_prompts["calculator"]
                },
                tools=[self._structure_analysis, self._scenario_analysis],
                verbose=True
            ),
            
            "evaluator": Agent(
                role="Solution Evaluator",
                goal="全面评估解决方案",
                backstory="你是一个专业的评估专家",
                llm_config={
                    "llm": self.llm,
                    "prompt_template": self.role_prompts["evaluator"]
                },
                tools=[self._check_completeness, self._check_coherence, self._check_actionability],
                verbose=True
            )
        }
    
    def _scenario_analysis(self, scenario_input: str) -> Dict:
        """情景分析工具
        
        参数:
            scenario_input: 包含情景分析所需信息的JSON字符串，格式如：
            {
                "context": "分析背景",
                "factors": ["考虑因素1", "考虑因素2", ...],
                "constraints": ["约束条件1", "约束条件2", ...],
                "objectives": ["目标1", "目标2", ...]
            }
        
        返回:
            情景分析结果的字典
        """
        try:
            # 解析输入
            input_data = json.loads(scenario_input) if isinstance(scenario_input, str) else scenario_input
            
            # 构建分析提示词
            prompt = PromptTemplate(
                template="""基于以下信息进行情景分析：

                背景：{context}

                需要考虑的因素：
                {factors}

                约束条件：
                {constraints}

                目标：
                {objectives}

                请提供详细的情景分析，包括：
                1. 可能的情景
                2. 每个情景的概率和影响
                3. 关键触发因素
                4. 应对策略

                输出格式要求为JSON：
                {
                    "scenarios": [
                        {
                            "scenario_id": "唯一标识符",
                            "name": "情景名称",
                            "description": "详细描述",
                            "probability": "发生概率(0-1)",
                            "impact": "影响程度(1-5)",
                            "triggers": ["触发因素1", "触发因素2", ...],
                            "strategies": ["策略1", "策略2", ...]
                        }
                    ],
                    "analysis_summary": {
                        "key_findings": ["主要发现1", "主要发现2", ...],
                        "critical_factors": ["关键因素1", "关键因素2", ...],
                        "recommendations": ["建议1", "建议2", ...]
                    }
                }""",
                input_variables=["context", "factors", "constraints", "objectives"]
            )
            
            # 生成分析
            analysis_prompt = prompt.format(
                context=input_data.get("context", ""),
                factors="\n".join(f"- {f}" for f in input_data.get("factors", [])),
                constraints="\n".join(f"- {c}" for c in input_data.get("constraints", [])),
                objectives="\n".join(f"- {o}" for o in input_data.get("objectives", []))
            )
            
            # 使用LLM进行分析
            response = self.llm(analysis_prompt)
            
            # 解析结果
            try:
                result = json.loads(response)
            except json.JSONDecodeError:
                # 如果无法解析为JSON，返回原始响应
                result = {
                    "error": "无法解析为JSON格式",
                    "raw_response": response
                }
            
            # 添加元数据
            result["metadata"] = {
                "timestamp": datetime.now().isoformat(),
                "input_factors": len(input_data.get("factors", [])),
                "input_constraints": len(input_data.get("constraints", [])),
                "scenarios_generated": len(result.get("scenarios", []))
            }
            
            return result
            
        except Exception as e:
            logging.error(f"Scenario analysis error: {e}")
            return {
                "error": str(e),
                "status": "error"
            }
    
    def _initialize_tools(self) -> List[Tool]:
        """初始化工具集"""
        return [
            Tool(
                name="RAG_Search",
                func=self._rag_search,
                description="搜索相关文档获取上下文信息"
            ),
            Tool(
                name="Structure_Analysis",
                func=self._structure_analysis,
                description="结构化分析问题和生成决策树"
            ),
            # 2. 网络搜索
            # Tool(
            #     name="Web_Search",
            #     func=DuckDuckGoSearchRun(),
            #     description="在互联网上搜索最新信息和数据"
            # ),
            
            # # 3. 维基百科查询
            # Tool(
            #     name="Wikipedia",
            #     func=WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper()),
            #     description="查询维基百科获取背景知识"
            # ),
            
            # # 4. Python 计算器
            # Tool(
            #     name="Python_Calculator",
            #     func=PythonREPLTool(),
            #     description="执行Python代码进行数学计算或数据处理"
            # ),
            
            # 5. 文件操作
            Tool(
                name="Read_File",
                func=ReadFileTool(),
                description="读取指定文件的内容"
            ),
            Tool(
                name="Write_File",
                func=WriteFileTool(),
                description="将内容写入指定文件"
            ),
            Tool(
                name="List_Directory",
                func=ListDirectoryTool(),
                description="列出指定目录下的文件"
            ),
            
            # 6. 人工反馈
            Tool(
                name="Human_Input",
                func=HumanInputRun(),
                description="当需要人工确认或输入时使用"
            ),
            
            # 7. 自定义市场分析工具
            Tool(
                name="Market_Analysis",
                func=self._market_analysis,
                description="分析市场数据和趋势"
            ),
            
            # 8. 财务计算工具
            Tool(
                name="Financial_Calculator",
                func=self._financial_calculator,
                description="进行财务相关的计算，如ROI、NPV等"
            )

        ]
    
    async def _market_analysis(self, analysis_params: Dict[str, Any]) -> Dict[str, Any]:
        """市场分析工具
        
        参数:
            analysis_params: {
                "market_segment": "目标市场",
                "competitors": ["竞争对手1", "竞争对手2", ...],
                "metrics": ["指标1", "指标2", ...],
                "time_range": "时间范围"
            }
            
        返回:
            市场分析结果
        """
        try:
            # 验证输入参数
            required_fields = ["market_segment", "competitors", "metrics"]
            for field in required_fields:
                if field not in analysis_params:
                    raise ValueError(f"Missing required field: {field}")
            
            # 收集市场数据
            market_data = await self._collect_market_data(analysis_params)
            
            # 竞争对手分析
            competitor_analysis = await self._analyze_competitors(
                analysis_params["competitors"],
                analysis_params["metrics"]
            )
            
            # 市场趋势分析
            trend_analysis = await self._analyze_market_trends(
                analysis_params["market_segment"],
                analysis_params.get("time_range", "1y")
            )
            
            return {
                "status": "success",
                "market_overview": {
                    "segment": analysis_params["market_segment"],
                    "size": market_data.get("market_size"),
                    "growth_rate": market_data.get("growth_rate"),
                    "key_trends": trend_analysis.get("trends", [])
                },
                "competitor_analysis": competitor_analysis,
                "opportunities": trend_analysis.get("opportunities", []),
                "threats": trend_analysis.get("threats", []),
                "recommendations": trend_analysis.get("recommendations", []),
                "metadata": {
                    "analysis_timestamp": datetime.now().isoformat(),
                    "data_sources": market_data.get("sources", []),
                    "confidence_score": market_data.get("confidence_score")
                }
            }
            
        except Exception as e:
            logging.error(f"Market analysis error: {e}")
            return {
                "status": "error",
                "error": str(e)
            }
        
    async def _web_search(self, query: str, search_type: str = "web") -> Dict[str, Any]:
        """通用网络搜索工具
        
        参数:
            query: 搜索查询
            search_type: 搜索类型 ("web", "news", "images")
            
        返回:
            搜索结果字典
        """
        try:
            # DuckDuckGo搜索
            results = DDGS(
                query,
                region=self.search_config["region"],
                max_results=self.search_config["max_results"],
                timeout=self.search_config["timeout"]
            )
            
            # 处理搜索结果
            processed_results = []
            for result in results:
                processed_results.append({
                    "title": result.get("title"),
                    "link": result.get("link"),
                    "snippet": result.get("snippet"),
                    "source": result.get("source"),
                    "published": result.get("published")
                })
            
            # 对结果进行相关性排序和去重
            unique_results = self._deduplicate_results(processed_results)
            sorted_results = self._sort_by_relevance(unique_results, query)
            
            return {
                "status": "success",
                "query": query,
                "search_type": search_type,
                "results": sorted_results[:self.search_config["max_results"]],
                "total_results": len(sorted_results),
                "metadata": {
                    "search_timestamp": datetime.now().isoformat(),
                    "search_engine": "DuckDuckGo",
                    "region": self.search_config["region"]
                }
            }
            
        except Exception as e:
            logging.error(f"Web search error: {e}")
            return {
                "status": "error",
                "error": str(e),
                "query": query,
                "results": []
            }
    async def _collect_market_data(self, params: Dict) -> Dict[str, Any]:
        """收集市场数据的辅助方法"""
        # 组合多个数据源的结果
        tasks = [
            self._rag_search(f"market size {params['market_segment']}"),
            self._web_search(f"{params['market_segment']} market analysis"),
            self._web_search(f"{params['market_segment']} industry report", "news")
        ]
        
        results = await asyncio.gather(*tasks)
        
        # 整合数据
        market_data = {
            "market_size": self._extract_market_size(results),
            "growth_rate": self._extract_growth_rate(results),
            "sources": self._collect_sources(results),
            "confidence_score": self._calculate_confidence(results)
        }
        
        return market_data

    def _deduplicate_results(self, results: List[Dict]) -> List[Dict]:
        """去除重复的搜索结果"""
        seen_urls = set()
        unique_results = []
        
        for result in results:
            url = result.get("link")
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_results.append(result)
                
        return unique_results

    def _sort_by_relevance(self, results: List[Dict], query: str) -> List[Dict]:
        """根据相关性对结果排序"""
        # 这里可以实现更复杂的相关性排序算法
        # 目前使用简单的关键词匹配
        query_keywords = set(query.lower().split())
        
        def calculate_relevance(result):
            text = f"{result.get('title', '')} {result.get('snippet', '')}".lower()
            matching_keywords = sum(1 for keyword in query_keywords if keyword in text)
            return matching_keywords
        
        return sorted(results, key=calculate_relevance, reverse=True)
    
    def _financial_calculator(self, params: str) -> str:
        """财务计算工具实现"""
        try:
            # 解析参数并进行计算
            # 例如：计算ROI、NPV、IRR等
            return f"计算结果: {params}"
        except Exception as e:
            return f"计算失败: {str(e)}"
    
    async def _rag_search(self, query: str) -> str:
        """执行 RAG 搜索"""
        try:
            # 使用 EnhancedRAGSystem 进行查询
            response = await self.rag_system.query({
                "query_str": query,
                "chat_history": [],  # 可以根据需要传入历史记录
                "mode": "rag"  # 使用 RAG 模式
            })
            
            # 格式化返回结果
            if isinstance(response, dict):
                # 提取答案和来源
                answer = response.get("answer", "")
                sources = response.get("sources", [])
                
                # 构建格式化的响应
                formatted_response = f"答案：{answer}\n\n"
                if sources:
                    formatted_response += "来源文档：\n"
                    for source in sources:
                        formatted_response += f"- {source}\n"
                
                return formatted_response
            else:
                return str(response)

        except Exception as e:
            logging.error(f"RAG search error: {e}")
            return f"搜索过程中出现错误: {str(e)}"
    
    def _structure_analysis(self, content: str) -> str:
        """结构化分析内容"""
        try:
            return f"分析结果: {content}"
        except Exception as e:
            logging.error(f"Analysis error: {e}")
            return f"分析出错: {str(e)}"

    def _create_agent_executor(self) -> AgentExecutor:
        try:
            """创建代理执行器"""
            # 使用标准的 PromptTemplate
            prompt = PromptTemplate(
                template="""你是一个决策分析专家。你的任务是分析问题并生成结构化的决策树。

            问题: {input}
            可用工具: {tools}
            历史记录: {chat_history}

            你必须按照以下格式回答：

            Thought: 首先思考当前需要做什么
            Action: 选择要使用的工具名称
            Action Input: 给工具的具体输入

            或者当你准备好最终答案时：

            Thought: 解释为什么你已经准备好了最终答案
            Final Answer: {{
                "decision_tree": {{
                    // 你的决策树 JSON 结构
                }}
            }}

            {agent_scratchpad}
            """,
                input_variables=["input", "tools", "chat_history", "agent_scratchpad"] 
            )

            print('Creating chain...')
 
            # 创建包装的 chain
            llm_chain = LLMChain(
                llm=self.llm,
                prompt=prompt
            )
            
            # 创建代理
            agent = LLMSingleActionAgent(
                llm_chain=llm_chain,
                output_parser=DecisionTreeOutputParser(),
                stop=["\n观察:"],
                allowed_tools=[tool.name for tool in self.tools],
                handle_parsing_errors=True
            )
            
            # 创建执行器
            return AgentExecutor.from_agent_and_tools(
                agent=agent,
                tools=self.tools,
                memory=self.memory,
                verbose=True,
                handle_parsing_errors=True,
                max_iterations=5,
                return_intermediate_steps=True,
                output_key="output",  # 明确指定输出键
            )
        except Exception as e:
            print(e)
            print('行号', e.__traceback__.tb_lineno)
            raise

    async def get_decision_tree(self, query: str) -> Dict[str, Any]:
        """获取决策树分析结果"""
        try:
            print("\n=== Starting Decision Tree Analysis ===")
            print(f"Query: {query}")
            
            # 准备输入参数
            inputs = {
                "input": query,
                "chat_history": self.memory.chat_memory.messages if self.memory.chat_memory.messages else [],
                "tools": "\n".join([f"{tool.name}: {tool.description}" for tool in self.tools]),
                "agent_scratchpad": ""
            }
            
            print("\nPrepared Inputs:")
            print(f"Tools: {inputs['tools'][:200]}...")
            print(f"Chat History Length: {len(inputs['chat_history'])}")
            
            try:
                # 使用 ainvoke 调用代理
                response = await self.agent_executor.ainvoke(inputs)
                
                print("\nAgent Response:")
                print(f"Output: {str(response.get('output', ''))[:200]}...")
                print(f"Steps: {len(response.get('intermediate_steps', []))} steps")
                
                # 处理结果
                result = response.get("output", "")
                steps = response.get("intermediate_steps", [])
                
                # 处理中间步骤
                processed_steps = []
                for i, step in enumerate(steps):
                    action, observation = step
                    print(f"\nStep {i+1}:")
                    print(f"Action: {action.tool if hasattr(action, 'tool') else 'No tool'}")
                    print(f"Thought: {action.log[:100] if hasattr(action, 'log') else 'No log'}...")
                    
                    processed_steps.append({
                        "thought": action.log.strip() if hasattr(action, 'log') else "",
                        "tool": action.tool if hasattr(action, 'tool') else "",
                        "tool_input": action.tool_input if hasattr(action, 'tool_input') else "",
                        "observation": str(observation)
                    })
                
                try:
                    # 尝试解析最终结果为 JSON
                    final_result = json.loads(result) if isinstance(result, str) else result
                    print("\nSuccessfully parsed JSON result")
                    return {
                        "result": final_result,
                        "steps": processed_steps,
                        "format": "json"
                    }
                except json.JSONDecodeError as je:
                    print(f"\nJSON Parse Error: {je}")
                    print(f"Raw result: {result[:200]}...")
                    return {
                        "result": result,
                        "steps": processed_steps,
                        "format": "text",
                        "note": "Response was not in JSON format"
                    }
                        
            except Exception as e:
                print(f"\nAgent Execution Error: {e}")
                print(f"Traceback: {traceback.format_exc()}")
                return {
                    "error": str(e),
                    "steps": []
                }
                        
        except Exception as e:
            print(f"\nTop Level Error: {e}")
            print(f"Traceback: {traceback.format_exc()}")
            logging.error(f"Agent execution error: {e}", exc_info=True)
            return {
                "error": str(e),
                "steps": []
            }
        
    def _check_completeness(self, analysis_result: dict) -> dict:
        """检查分析结果的完整性
        
        检查维度：
        1. 情势分析完整性
        2. 状况评估完整性
        3. 对策规划完整性
        """
        try:
            score = 0
            issues = []
            
            # 1. 检查基本结构
            required_fields = ["analysis_results", "scenarios"]
            for field in required_fields:
                if not self._check_field_exists(analysis_result, field):
                    issues.append(f"缺少必要字段: {field}")
                else:
                    score += 1
            
            # 2. 检查情势分析完整性
            if "scenarios" in analysis_result.get("analysis_results", {}):
                for i, scenario in enumerate(analysis_result["analysis_results"]["scenarios"]):
                    scenario_score, scenario_issues = self._check_scenario_completeness(scenario, i)
                    score += scenario_score
                    issues.extend(scenario_issues)
            
            # 计算完整性得分 (0-10)
            max_score = self._calculate_max_completeness_score(analysis_result)
            normalized_score = min(10, (score / max_score) * 10) if max_score > 0 else 0
            
            return {
                "score": normalized_score,
                "issues": issues,
                "status": "complete" if normalized_score >= 7 else "incomplete",
                "details": {
                    "scenario_coverage": f"{len(analysis_result.get('analysis_results', {}).get('scenarios', []))} scenarios analyzed",
                    "missing_elements": issues
                }
            }
            
        except Exception as e:
            logging.error(f"Completeness check error: {e}")
            return {"score": 0, "issues": [str(e)], "status": "error"}

    def _check_scenario_completeness(self, scenario: dict, index: int) -> tuple:
        """检查单个情势的完整性"""
        score = 0
        issues = []
        
        # 检查必要字段
        required_fields = {
            "scenario_id": "唯一标识符",
            "name": "情景名称",
            "description": "详细描述",
            "external_factors": "外部因素",
            "internal_factors": "内部因素",
            "timeline": "时间维度",
            "stakeholders": "利益相关者",
            "probability": "发生概率",
            "impact": "影响程度",
            "strategies": "应对策略"
        }
        
        for field, description in required_fields.items():
            if not self._check_field_exists(scenario, field):
                issues.append(f"情势 {index+1} 缺少{description}")
            else:
                score += 1
                
                # 检查内容质量
                if field in ["description", "impact"]:
                    content = scenario[field]
                    if len(str(content)) < 50:
                        issues.append(f"情势 {index+1} 的{description}过于简短")
                    else:
                        score += 0.5
        
        return score, issues

    def _check_coherence(self, analysis_result: dict) -> dict:
        """检查分析结果的连贯性
        
        检查维度：
        1. 逻辑一致性
        2. 因果关系
        3. 策略匹配度
        """
        try:
            score = 0
            issues = []
            
            if "analysis_results" in analysis_result:
                results = analysis_result["analysis_results"]
                
                # 1. 检查情势间的逻辑关系
                scenarios = results.get("scenarios", [])
                for i, scenario in enumerate(scenarios):
                    # 检查外部因素与内部因素的关联
                    external = scenario.get("external_factors", {})
                    internal = scenario.get("internal_factors", {})
                    strategies = scenario.get("strategies", [])
                    
                    # 检查因果关系
                    if not self._check_cause_effect_relationship(external, internal, strategies):
                        issues.append(f"情势 {i+1} 的因果关系不清晰")
                    else:
                        score += 2
                    
                    # 检查策略匹配度
                    strategy_score = self._check_strategy_alignment(scenario)
                    score += strategy_score
                    
            # 计算连贯性得分
            max_score = len(results.get("scenarios", [])) * 3
            normalized_score = min(10, (score / max_score) * 10) if max_score > 0 else 0
            
            return {
                "score": normalized_score,
                "issues": issues,
                "status": "coherent" if normalized_score >= 7 else "incoherent",
                "details": {
                    "logic_consistency": "检查逻辑一致性的详细结果",
                    "causal_relationships": "因果关系的分析",
                    "strategy_alignment": "策略匹配度的评估"
                }
            }
            
        except Exception as e:
            logging.error(f"Coherence check error: {e}")
            return {"score": 0, "issues": [str(e)], "status": "error"}

    def _check_actionability(self, analysis_result: dict) -> dict:
        """检查分析结果的可操作性
        
        检查维度：
        1. 策略具体性
        2. 资源需求明确性
        3. 时间规划合理性
        4. 风险管理完备性
        """
        try:
            score = 0
            issues = []
            
            if "analysis_results" in analysis_result:
                results = analysis_result["analysis_results"]
                scenarios = results.get("scenarios", [])
                
                for i, scenario in enumerate(scenarios):
                    strategies = scenario.get("strategies", [])
                    
                    for j, strategy in enumerate(strategies):
                        # 检查策略具体性
                        action_score = self._check_strategy_specificity(strategy)
                        score += action_score
                        
                        # 检查资源规划
                        resource_score = self._check_resource_planning(strategy)
                        score += resource_score
                        
                        # 检查时间规划
                        timeline_score = self._check_timeline_planning(strategy)
                        score += timeline_score
                        
                        # 检查风险管理
                        risk_score = self._check_risk_management(strategy)
                        score += risk_score
            
            # 计算可操作性得分
            total_strategies = sum(len(s.get("strategies", [])) for s in scenarios)
            max_score = total_strategies * 4  # 4个维度每个1分
            normalized_score = min(10, (score / max_score) * 10) if max_score > 0 else 0
            
            return {
                "score": normalized_score,
                "issues": issues,
                "status": "actionable" if normalized_score >= 7 else "not_actionable",
                "details": {
                    "strategy_specificity": "策略具体性评分",
                    "resource_planning": "资源规划评分",
                    "timeline_planning": "时间规划评分",
                    "risk_management": "风险管理评分"
                }
            }
            
        except Exception as e:
            logging.error(f"Actionability check error: {e}")
            return {"score": 0, "issues": [str(e)], "status": "error"}


class EnhancedRAGSystem:
    """基于 LlamaIndex 的增强 RAG 系统"""
    
    def __init__(self, persist_dir: str = "./storage"):
        """初始化 RAG 系统"""
        try:
            # 初始化 Langfuse
            self.langfuse = Langfuse(
                public_key="pk-lf-dd036c0c-2428-4f18-b287-7a173f910024",
                secret_key="sk-lf-7b0212de-5abf-47d9-b520-f0b22740877a",
                host="http://localhost:3000"
            )
            
            self.langfuse_callback_handler = LlamaIndexCallbackHandler()

            # 修改 LlamaIndex 的全局设定
            Settings.callback_manager = CallbackManager([self.langfuse_callback_handler])

            # 添加 prompt 缓存
            self.prompt_cache = {}


            # 1. 设置基础配置
            self.persist_dir = Path(persist_dir)
            self.conversations = {}
            self.document_reader = DocumentReader()
            
            # 2. 初始化模型路径
            base_dir = Path(os.path.abspath(os.path.dirname(__file__)))
            self.models_dir = base_dir.parent / "models"
            
            # 3. 配置 LlamaIndex 设置
            self._configure_settings()
            
            # 4. 加载或创建索引
            self.index = self._load_or_create_index()
            
            # 5. 创建聊天引擎
            self.chat_engine = self._create_chat_engine()

            # 增强监控配置
            self.metrics = {
                "retrieval": {
                    "total_calls": 0,
                    "avg_latency": 0,
                    "total_latency": 0,
                    "success_rate": 0,
                    "success_count": 0,
                    "failure_count": 0
                },
                "generation": {
                    "total_calls": 0,
                    "avg_latency": 0,
                    "total_latency": 0,
                    "success_rate": 0,
                    "success_count": 0,
                    "failure_count": 0,
                    "avg_tokens": 0,
                    "total_tokens": 0
                },
                "user_queries": [],
                "response_quality": {
                    "context_relevance": [],
                    "answer_completeness": [],
                    "response_time": []
                }
            }
            
            # 设置定期指标上报
            # self.setup_metrics_reporting()

            # 初始化决策树代理， 这里可以实现 Agent 
            # 注意这个增强型方法是用来做 LLM + rag 的，现在在测试 agent，而对话机器人可以直接对接和初始化agent
            # self.decision_agent = DecisionTreeAgent(
            #     index=self.index,
            #     langfuse_callback_handler=self.langfuse_callback_handler
            # )

            logging.info("RAG system initialized successfully")
            
        except Exception as e:
            logging.error(f"Error initializing RAG system: {e}")
            raise
        
    def _configure_settings(self):
        """配置 LlamaIndex 全局设置"""
        try:
            # 1. 配置 LLM 与高级参数
            Settings.llm = Ollama(
                model="deepseek-r1:14b",
                temperature=0.7,
                request_timeout=120,  # 增加超时时间
                top_p=0.9,  # 添加top_p参数提高多样性
                context_window=8192,  # 明确设置上下文窗口
                max_tokens=4096,  # 设置最大生成长度
            )
            Settings.llm = Ollama(
                model="deepseek-r1:32b",
                temperature=0.7,
                request_timeout=120,
                top_p=0.9,
                context_window=8192,  # 减小上下文窗口
                max_tokens=4096,      # 减小最大生成长度
            )
            Settings.llm = Ollama(
                model="deepseek-r1:14b",
                temperature=0.7,
                request_timeout=120,
                top_p=0.9,
                context_window=8192,  # 减小上下文窗口
                max_tokens=4096,      # 减小最大生成长度
            )
            
            # 2. 配置嵌入模型 - 使用本地BGE模型
            bge_model_path = str(self.models_dir / "bge-large-zh")
            logging.info(f"Loading embedding model from: {bge_model_path}")
            
            Settings.embed_model = HuggingFaceEmbedding(
                model_name=bge_model_path,
                embed_batch_size=32,  # 批处理大小，加速嵌入
                cache_folder=str(self.models_dir),  # 确保使用本地缓存
            )
            
            # 3. 配置文本分割 - 针对中文优化
            Settings.chunk_size = 512
            Settings.chunk_overlap = 128  # 增加重叠以提高连贯性
            
            # 4. 配置节点解析器 - 使用更高级的分割器
            from llama_index.core.node_parser import SentenceSplitter
            Settings.node_parser = SentenceSplitter(
                chunk_size=512,
                chunk_overlap=128,
                paragraph_separator="\n\n",
                secondary_chunking_regex="(?<=。|！|？|；|;|\.|!|\?)\s*",  # 中文句子边界
                tokenizer=lambda x: jieba.lcut(x)  # 使用jieba分词
            )
            
            # 5. 配置高级检索选项
            self.retrieval_config = {
                "similarity_top_k": 5,  # 检索文档数
                "reranking_enabled": True,  # 启用重排序
                "hybrid_search": True,  # 启用混合搜索
                "filters": None,  # 动态过滤器
                "alpha": 0.5,  # 混合搜索权重
            }
            
            # 6. 配置重排序模型
            # if self.retrieval_config["reranking_enabled"]:
            #     # 尝试加载交叉编码器
            #     try:
            #         cross_encoder_path = str(self.models_dir / "ms-marco-MiniLM")
            #         if os.path.exists(cross_encoder_path):
            #             from sentence_transformers import CrossEncoder
            #             self.cross_encoder = CrossEncoder(cross_encoder_path)
            #             logging.info(f"Loaded cross-encoder from {cross_encoder_path}")
                        
            #             # 创建自定义重排序器
            #             from llama_index.core.postprocessor.types import BaseNodePostprocessor
                        
            #             class CrossEncoderReranker(BaseNodePostprocessor):
            #                 # 显式声明允许的属性，解决 __slots__ 限制
            #                 __slots__ = ("cross_encoder", "top_n")
                            
            #                 def __init__(self, cross_encoder, top_n=3):
            #                     # 必须调用父类初始化方法
            #                     super().__init__()  
            #                     self.cross_encoder = cross_encoder
            #                     self.top_n = top_n
                                
            #                 def _postprocess_nodes(self, nodes, query_str):
            #                     # 原有逻辑保持不变
            #                     if not nodes:
            #                         return nodes
            #                     text_pairs = [(query_str, node.text) for node in nodes]
            #                     scores = self.cross_encoder.predict(text_pairs)
            #                     for i, node in enumerate(nodes):
            #                         node.score = float(scores[i])
            #                     sorted_nodes = sorted(nodes, key=lambda x: x.score, reverse=True)
            #                     return sorted_nodes[:self.top_n]
                        
            #             # 使用自定义交叉编码器重排序器
            #             self.reranker = CrossEncoderReranker(self.cross_encoder, top_n=3)
            #             logging.info("Using CrossEncoderReranker for reranking")
            #         else:
            #             # 回退到相似度重排序器
            #             from llama_index.core.postprocessor import SimilarityPostprocessor
            #             self.reranker = SimilarityPostprocessor(similarity_cutoff=0.7)
            #             logging.info("Using SimilarityPostprocessor for reranking")
            #     except Exception as ce:
            #         # 出错时回退到相似度重排序器
            #         from llama_index.core.postprocessor import SimilarityPostprocessor
            #         self.reranker = SimilarityPostprocessor(similarity_cutoff=0.7)
            #         logging.warning(f"Could not load cross-encoder, using SimilarityPostprocessor: {ce}")
            
            # self.prompt_templates_for_strategy = {
            #     # 第1层：结构化信息萃取，第一轮应该直接使用其它方法定义的提示词，在后面的层级中进行增强
            #     "L1_extraction": {
            #         "default": self._get_or_create_langfuse_prompt(
            #             name="L1_structured_extraction",
            #             type="chat",
            #             prompt=[
            #                 {"role": "system", "content": """你是一个决策分析专家，任务是根据用户输入拆解场景并生成结构化的决策树。
            #                 你的输出必须是标准的 JSON 格式，除了 JSON 外不得包含任何其他内容。
            #                 JSON 结构：
            #                 {
            #                     "scene": "场景描述",
            #                     "situations": [
            #                         {"name": "情势名称", "description": "描述", "impact": "影响"},
            #                         ...
            #                     ]
            #                 }
            #                 """},

            #                 {"role": "user", "content": """
            #                 拆解决策场景并识别情势：
            #                 初始问题：{query_str}

            #                 分析步骤：
            #                 1. 场景概述：简要描述决策场景的关键背景和目标。
            #                 2. 多维度拆解：
            #                 - 时间维度：考虑过去趋势和未来可能性。
            #                 - 空间维度：分析影响范围（公司、行业、市场等）。
            #                 - 主体维度：识别关键角色或利益相关者。
            #                 3. 情势识别：列出该场景下可能存在的不同情势及其影响。
            #                 """
            #             }]
                        
            #         ),
            #         "expert_mode": ... # 专业领域增强版
            #     },
                
            #     # 第2层：深度认知定位
            #     "L2_conditions_analysis": {
            #         "default": self._get_or_create_langfuse_prompt(
            #             name="L2_conditions_extraction",
            #             type="chat",
            #             prompt=[
            #                 {"role": "system", "content": """
            #                 你是一个决策分析专家，任务是分析情势下的状况并扩展决策树。
            #                 你的输出必须是标准的 JSON 格式，除了 JSON 外不得包含任何其他内容。
            #                 JSON 结构：
            #                 {
            #                     "situations": [
            #                         {
            #                             "name": "情势名称",
            #                             "description": "描述",
            #                             "impact": "影响",
            #                             "conditions": [
            #                                 {"name": "状况名称", "description": "描述"},
            #                                 ...
            #                             ]
            #                         },
            #                         ...
            #                     ]
            #                 }
            #                 """},
            #                 {"role": "user", "content": """
            #                 分析情势下的状况：
            #                 上一层输出：{L1_output}

            #                 分析步骤：
            #                 1. 针对每个情势，列出可能出现的状况。
            #                 2. 聚焦方向：补充金融和技术维度未出现的状况。
            #                 3. 为每个状况提供简要描述。
            #                 """}
            #             ]
            #         )
            #     },
                
            #     # 第3层：矛盾消解与增强
            #     "L3_solutions_exploration": {
            #         "default": self._get_or_create_langfuse_prompt(
            #             name="L3_solutions_extraction",
            #             type="chat",
            #             prompt=[
            #                 {"role": "system", "content": """
            #                 你是一个决策分析专家，任务是探索状况下的解决方案并扩展决策树。
            #                 你的输出必须是标准的 JSON 格式，除了 JSON 外不得包含任何其他内容。
            #                 JSON 结构：
            #                 {
            #                     "situations": [
            #                         {
            #                             "name": "情势名称",
            #                             "conditions": [
            #                                 {
            #                                     "name": "状况名称",
            #                                     "solutions": [
            #                                         {"name": "解决方案名称", "description": "描述"},
            #                                         ...
            #                                     ]
            #                                 },
            #                                 ...
            #                             ]
            #                         },
            #                         ...
            #                     ]
            #                 }
            #                 """},
            #                 {"role": "user", "content": """
            #                 探索状况下的解决方案：
            #                 上一层输出：{L2_output}

            #                 分析步骤：
            #                 1. 针对每个状况，提出多种可能的解决方案。
            #                 2. 聚焦于金融、技术、人文维度，确保多样性。
            #                 3. 为每个解决方案提供简要描述。
            #                 """}
            #             ]
            #         )
            #     },
                
            #     # 第4层：多维重构
            #     "L4_solution_refinement": {
            #         "default": self._get_or_create_langfuse_prompt(
            #             name="L4_refinement",
            #             type="chat",
            #             prompt=[
            #                 {"role": "system", "content": """
            #                 你是一个决策分析专家，任务是细化解决方案并扩展决策树。
            #                 你的输出必须是标准的 JSON 格式，除了 JSON 外不得包含任何其他内容。
            #                 JSON 结构：
            #                 {
            #                     "situations": [
            #                         {
            #                             "name": "情势名称",
            #                             "conditions": [
            #                                 {
            #                                     "name": "状况名称",
            #                                     "solutions": [
            #                                         {
            #                                             "name": "解决方案名称",
            #                                             "steps": [
            #                                                 {"name": "步骤名称", "description": "描述"},
            #                                                 ...
            #                                             ]
            #                                         },
            #                                         ...
            #                                     ]
            #                                 },
            #                                 ...
            #                             ]
            #                         },
            #                         ...
            #                     ]
            #                 }
            #                 """},
            #                 {"role": "user", "content": """
            #                 细化解决方案：
            #                 上一层输出：{L3_output}

            #                 分析步骤：
            #                 1. 针对每个解决方案，列出具体的执行步骤。
            #                 2. 提供简要描述，确保步骤清晰且可操作。
            #                 3. 为每个解决方案扩展至少两个执行步骤。
            #                 """}
            #             ]
            #         )
            #     },
                
            #     # 第5层：元认知监控
            #     "L5_decision_optimization": {
            #         "default": self._get_or_create_langfuse_prompt(
            #             name="L5_optimization",
            #             type="chat",
            #             prompt=[
            #                 {"role": "system", "content": """
            #                 你是一个决策分析专家，任务是整合决策树并提出优化建议。
            #                 你的输出必须是标准的 JSON 格式，除了 JSON 外不得包含任何其他内容。
            #                 JSON 结构：
            #                 {
            #                     "decision_tree": {
            #                         "situations": [
            #                             {
            #                                 "name": "情势名称",
            #                                 "conditions": [
            #                                     {
            #                                         "name": "状况名称",
            #                                         "solutions": [
            #                                             {
            #                                                 "name": "解决方案名称",
            #                                                 "steps": [
            #                                                     {"name": "步骤名称", "description": "描述"},
            #                                                     ...
            #                                                 ],
            #                                                 "risk": "风险描述",
            #                                                 "benefit": "收益描述"
            #                                             },
            #                                             ...
            #                                         ]
            #                                     },
            #                                     ...
            #                                 ]
            #                             },
            #                             ...
            #                         ]
            #                     },
            #                     "optimal_path": "最优路径描述",
            #                     "recommendations": "实施建议",
            #                     "cautions": "注意事项"
            #                 }
            #                 """},
            #                 {"role": "user", "content": """
            #                 整合与优化决策：
            #                 上一层输出：{L4_output}

            #                 分析步骤：
            #                 1. 整合决策树：汇总所有情势、状况和解决方案的信息。
            #                 2. 比较分析：基于风险与收益，评估每个解决方案的优劣。
            #                 3. 提出建议：推荐最优路径并说明理由。
            #                 """}
            #             ]
            #         )
            #     }
            # }

            
            
            # 8. 配置回调管理器 - 添加日志记录
            from llama_index.core.callbacks import CallbackManager, LlamaDebugHandler
            
            debug_handler = LlamaDebugHandler(print_trace_on_end=False)
            Settings.callback_manager = CallbackManager([self.langfuse_callback_handler, debug_handler])
            
            # 9. 配置缓存
            from llama_index.core.indices.vector_store import VectorStoreIndex
            from llama_index.core.query_engine import RetrieverQueryEngine
            
            # 启用查询缓存
            self.query_cache = {}
            
            logging.info("LlamaIndex settings configured successfully")
            
        except Exception as e:
            logging.error(f"Error configuring settings: {e}")
            raise

    

    def _load_or_create_index(self) -> VectorStoreIndex:
        """加载或创建向量索引"""
        try:
            # 检查存储目录和文件是否存在
            docstore_path = self.persist_dir / "docstore.json"
            
            if docstore_path.exists():
                try:
                    # 尝试加载现有索引
                    logging.info("Found existing index, attempting to load...")
                    storage_context = StorageContext.from_defaults(
                        persist_dir=str(self.persist_dir)
                    )
                    index = load_index_from_storage(storage_context)
                    logging.info("Successfully loaded existing index")
                    return index
                except Exception as load_error:
                    logging.warning(f"Failed to load existing index: {load_error}")
                    logging.info("Will create new index instead")
                    # 如果加载失败，继续创建新索引
            
            # 创建新索引
            logging.info("Creating new index...")
            documents = self._load_all_documents()
            
            if not documents:
                logging.warning("No documents found for indexing")
                # 创建空索引而不是抛出错误
                index = VectorStoreIndex([])
            else:
                logging.info(f"Creating index from {len(documents)} documents")
                index = VectorStoreIndex.from_documents(documents)
            
            # 确保存储目录存在并持久化
            self.persist_dir.mkdir(parents=True, exist_ok=True)
            index.storage_context.persist(persist_dir=str(self.persist_dir))
            logging.info(f"New index created and persisted to {self.persist_dir}")
            
            return index
            
        except Exception as e:
            logging.error(f"Unexpected error in index operations: {e}")
            # 创建一个空的索引作为后备方案
            logging.info("Creating empty index as fallback")
            return VectorStoreIndex([])
            
    def _load_all_documents(self) -> List[Document]:
        """递归加载所有文档"""
        documents = []
        base_path = Path("./knowledge_base")
        
        # 文件类型到读取器的映射
        readers = {
            ".pdf": self.document_reader.read_pdf,
            ".docx": self.document_reader.read_docx,
            ".xlsx": self.document_reader.read_excel,
            ".xls": self.document_reader.read_excel,
            ".txt": self.document_reader.read_text,
            ".md": self.document_reader.read_text,
        }
        
        try:
            # 检查基础目录是否存在
            if not base_path.exists():
                logging.warning(f"Knowledge base directory not found: {base_path}")
                return []
                
            # 递归遍历所有文件
            for file_path in base_path.rglob("*"):
                if file_path.is_file() and file_path.suffix.lower() in readers:
                    logging.info(f"Processing file: {file_path}")
                    
                    try:
                        docs = readers[file_path.suffix.lower()](file_path)
                        if docs:
                            documents.extend(docs)
                            logging.info(f"Successfully loaded {len(docs)} documents from {file_path}")
                        else:
                            logging.warning(f"No valid content found in {file_path}")
                    except Exception as e:
                        logging.error(f"Error processing file {file_path}: {e}")
                        continue
            
            # 加载数据库文档
            # try:
            #     db_docs = self._load_from_database()
            #     if db_docs:
            #         documents.extend(db_docs)
            #         logging.info(f"Successfully loaded {len(db_docs)} documents from database")
            # except Exception as e:
            #     logging.error(f"Error loading database documents: {e}")
            
            total_docs = len(documents)
            if total_docs > 0:
                logging.info(f"Successfully loaded {total_docs} documents in total")
            else:
                logging.warning("No documents were loaded")
            
            return documents
            
        except Exception as e:
            logging.error(f"Error in document loading process: {e}")
            return []
            
    def _create_chat_engine(self):
        """创建对话引擎"""
        return self.index.as_chat_engine(
            chat_mode="context",
            verbose=True,
            streaming=True,
            callbacks=[self.langfuse_callback_handler]
        )
    
    def _clean_think_tags(self, text: str) -> str:
        """删除被<think></think>标签包裹的内容"""
        return re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)
        
    # def get_response_stream(self, query: str, conversation_id: str = None):
    #     """获取流式响应"""
    #     start_time = time.time()
    #     trace = None
    #     retry_count = 0
    #     generation_span = None
    #     max_retries = 2  # 最大重试次数
    #     max_context_length = 1000

    #     try:
    #         if not conversation_id:
    #             conversation_id = str(uuid.uuid4())
            
    #         # 创建跟踪
    #         trace = self.langfuse.trace(
    #             id=conversation_id,
    #             name="rag_query",
    #             metadata={
    #                 "conversation_id": conversation_id,
    #                 "timestamp": datetime.datetime.now().isoformat(),
    #                 "user_query": query,
    #                 "query_length": len(query),
    #                 "query_language": self._detect_language(query)
    #             }
    #         )
            
    #         # 1. 查询分析阶段
    #         query_analysis_span = trace.span(name="query_analysis")
    #         try:
    #             # 分析查询意图和关键词
    #             query_analysis = self._analyze_query(query)
    #             query_analysis_span.update(output=query_analysis)
    #             query_analysis_span.end()
    #         except Exception as e:
    #             query_analysis_span.update(
    #                 status="error",
    #                 metadata={"error": str(e)}
    #             )
    #             query_analysis_span.end()
            
    #         # 2. 文档检索阶段
    #         retrieval_span = trace.span(name="document_retrieval")
    #         retrieval_start = time.time()
            
    #         try:
    #             # 应用动态过滤器
    #             filters = self._get_filters_for_query(query)
                
    #             # 执行检索
    #             retriever = self.index.as_retriever(
    #                 similarity_top_k=self.retrieval_config["similarity_top_k"]
    #             )
    #             nodes = retriever.retrieve(query)
                
    #             # 应用重排序
    #             if self.retrieval_config["reranking_enabled"] and len(nodes) > 0:
    #                 nodes = self.reranker.postprocess_nodes(nodes, query_str=query)
                
    #             retrieval_time = time.time() - retrieval_start
                
    #             # 更新检索指标
    #             self.metrics["retrieval"]["total_calls"] += 1
    #             self.metrics["retrieval"]["total_latency"] += retrieval_time
    #             self.metrics["retrieval"]["avg_latency"] = (
    #                 self.metrics["retrieval"]["total_latency"] / 
    #                 self.metrics["retrieval"]["total_calls"]
    #             )
    #             self.metrics["retrieval"]["success_count"] += 1
    #             self.metrics["retrieval"]["success_rate"] = (
    #                 self.metrics["retrieval"]["success_count"] / 
    #                 self.metrics["retrieval"]["total_calls"]
    #             )
                
    #             # 记录检索结果
    #             retrieval_span.update(
    #                 output={
    #                     "num_docs": len(nodes),
    #                     "retrieval_time_ms": retrieval_time * 1000,
    #                     "retrieved_docs": [
    #                         {
    #                             "content": node.text[:200],
    #                             "score": float(node.score) if hasattr(node, 'score') else None,
    #                             "doc_id": node.node_id if hasattr(node, 'node_id') else None,
    #                             "metadata": node.metadata
    #                         }
    #                         for node in nodes
    #                     ],
    #                     "filters_applied": filters
    #                 }
    #             )
    #             retrieval_span.end()
                
    #         except Exception as e:
    #             self.metrics["retrieval"]["failure_count"] += 1
    #             retrieval_span.update(
    #                 status="error",
    #                 metadata={"error": str(e)}
    #             )
    #             retrieval_span.end()
    #             raise

    #         # responses = {
    #         #     "L1": "",  # 结构化信息萃取层的响应
    #         #     "L2": "",  # 深度认知定位层的响应
    #         #     "L3": "",  # 矛盾消解层的响应
    #         #     "L4": "",  # 多维重构层的响应
    #         #     "L5": ""   # 元认知监控层的响应
    #         # }
    #         responses = {}
    #         generation_span = trace.span(name="cognitive_processing")
            
    #         # 处理每一层
    #         # 步骤1：结构化信息萃取（使用RAG）
    #         yield json.dumps({"phase": "L1_start", "message": "结构化信息萃取"}, ensure_ascii=False) + '\n'

    #         l1_template = self._select_prompt_template(query=query, nodes=nodes, layer="L1")
    #         l1_engine = self.index.as_chat_engine(
    #             chat_mode="context",
    #             verbose=True,
    #             qa_prompt=l1_template,
    #             streaming=True,
    #             callbacks=[self.langfuse_callback_handler]
    #         )
    #         l1_response = l1_engine.stream_chat(query, chat_history=[])
    #         responses["L1"] = "".join(str(token) for token in l1_response.response_gen)
    #         yield json.dumps({"phase": "L1_complete", "message": "完成结构化信息萃取"}, ensure_ascii=False) + '\n'

    #         # 提取L1的问题作为记录
    #         cleaned_l1_response = self._clean_think_tags(responses["L1"])
            
    #         print('responses["L1"]',cleaned_l1_response)

    #         # 步骤2：深度认知定位
    #         yield json.dumps({"phase": "L2_start", "message": "深度认知定位"}, ensure_ascii=False) + '\n'
    #         l2_template = self._select_prompt_template(query=query, nodes=[], layer="L2")
    #         l2_engine = self.index.as_chat_engine(
    #             chat_mode="context",
    #             verbose=True,
    #             qa_prompt=l2_template,
    #             streaming=True,
    #             callbacks=[self.langfuse_callback_handler]
    #         )
    #         # 使用L1的响应作为L2的输入
    #         l2_response = l2_engine.stream_chat(
    #             responses["L1"], 
    #             chat_history=[ChatMessage(role="assistant", content=f"L1_output: {cleaned_l1_response}")] # 使用被切割的响应作为记录
    #         )
    #         responses["L2"] = "".join(str(token) for token in l2_response.response_gen)
    #         yield json.dumps({"phase": "L2_complete", "message": "完成深度认知定位"}, ensure_ascii=False) + '\n'

    #         # 提取L2的问题作为记录
    #         cleaned_l2_response = self._clean_think_tags(responses["L2"])
    #         print('responses["L2"]')

    #         # 步骤3：矛盾消解与增强
    #         yield json.dumps({"phase": "L3_start", "message": "矛盾消解与增强"}, ensure_ascii=False) + '\n'
    #         l3_template = self._select_prompt_template(query=query, nodes=[], layer="L3")
    #         l3_engine = self.index.as_chat_engine(
    #             chat_mode="context",
    #             verbose=True,
    #             qa_prompt=l3_template,
    #             streaming=True,
    #             callbacks=[self.langfuse_callback_handler]
    #         )
    #         l3_response = l3_engine.stream_chat(
    #             responses["L2"],
    #             chat_history=[
    #                 ChatMessage(role="assistant", content=f"L1_output: {cleaned_l1_response}"),
    #                 ChatMessage(role="assistant", content=f"L2_output: {cleaned_l2_response}")
    #             ]
    #         )
    #         responses["L3"] = "".join(str(token) for token in l3_response.response_gen)
    #         yield json.dumps({"phase": "L3_complete", "message": "完成矛盾消解与增强"}, ensure_ascii=False) + '\n'

    #         # 提取L3的问题作为记录
    #         cleaned_l3_response = self._clean_think_tags(responses["L3"])
    #         print('responses["L3"]')

    #         # 步骤4：多维重构
    #         yield json.dumps({"phase": "L4_start", "message": "多维重构"}, ensure_ascii=False) + '\n'
    #         l4_template = self._select_prompt_template(query=query, nodes=[], layer="L4")
    #         l4_engine = self.index.as_chat_engine(
    #             chat_mode="context",
    #             verbose=True,
    #             qa_prompt=l4_template,
    #             streaming=True,
    #             callbacks=[self.langfuse_callback_handler]
    #         )
    #         l4_response = l4_engine.stream_chat(
    #             responses["L3"],
    #             chat_history=[
    #                 ChatMessage(role="assistant", content=f"L2_output: {cleaned_l2_response}"),
    #                 ChatMessage(role="assistant", content=f"L3_output: {cleaned_l3_response}")
    #             ]
    #         )
    #         responses["L4"] = "".join(str(token) for token in l4_response.response_gen)
    #         yield json.dumps({"phase": "L4_complete", "message": "完成多维重构"}, ensure_ascii=False) + '\n'
    #         # 提取L4的问题作为记录
    #         cleaned_l4_response = self._clean_think_tags(responses["L4"])
    #         print('responses["L4"]')

    #         # 步骤5：元认知监控
    #         # yield json.dumps({"phase": "L5_start", "message": "元认知监控"}, ensure_ascii=False) + '\n'
    #         l5_template = self._select_prompt_template(query=query, nodes=[], layer="L5")
    #         l5_engine = self.index.as_chat_engine(
    #             chat_mode="context",
    #             verbose=True,
    #             qa_prompt=l5_template,
    #             streaming=True,
    #             callbacks=[self.langfuse_callback_handler]
    #         )
    #         l5_response = l5_engine.stream_chat(
    #             responses["L4"],
    #             chat_history=[
    #                 ChatMessage(role="assistant", content=f"L3_output: {cleaned_l3_response}"),
    #                 ChatMessage(role="assistant", content=f"L4_output: {cleaned_l4_response}")
    #             ]
    #         )
            
    #         # 流式输出L5的响应
    #         final_response = ""
    #         for token in l5_response.response_gen:
    #             token_str = str(token)
    #             final_response += token_str
    #             # 直接发送内容，不需要额外的包装
    #             yield json.dumps({"content": token_str}, ensure_ascii=False) + '\n'
    #             print('final_response',final_response)
            
    #         responses["L5"] = final_response
    #         # yield json.dumps({"phase": "L5_complete", "message": "完成元认知监控"}, ensure_ascii=False) + '\n'

    #         # 更新会话历史和指标
    #         #self._update_conversation_history(conversation_id, query, responses["L5"], nodes)

    #         self._update_metrics(
    #             start_time=start_time,
    #             responses=responses,
    #             trace=trace,
    #             nodes=nodes,
    #             generation_span=generation_span
    #         )
    #     except Exception as e:
    #         logging.error(f"Error in stream response: {e}")
    #         # 确保在错误情况下也更新指标
    #         if generation_span or trace:
    #             self._update_metrics(
    #                 start_time=start_time,
    #                 responses=responses,
    #                 trace=trace,
    #                 nodes=nodes,
    #                 generation_span=generation_span
    #             )
    #         yield json.dumps({
    #             "error": f"发生错误: {str(e)}",
    #             "error_type": type(e).__name__
    #         }, ensure_ascii=False) + '\n'

    async def get_response_stream(self, query: str, conversation_id: str = None):
        """获取流式响应"""
        try:
            # 使用决策树代理获取分析结果
            result = await self.decision_agent.get_decision_tree(query)
            
            # 转换为流式输出
            yield json.dumps({"phase": "analysis_start"}) + '\n'
            yield json.dumps({"content": json.dumps(result, ensure_ascii=False)}) + '\n'
            yield json.dumps({"phase": "analysis_complete"}) + '\n'
            
        except Exception as e:
            logging.error(f"Error in cognitive processing: {e}")
            yield json.dumps({"error": str(e)}) + '\n'

    def _truncate_text(self, text: str, max_length: int = 500) -> str:
        """截断文本，保持主要信息"""
        if len(text) <= max_length:
            return text
        return text[:max_length] + "..."

    def _update_metrics(self, start_time: float, responses: dict, trace, nodes: list, generation_span):
        """更新和记录指标
        
        Args:
            start_time (float): 处理开始时间
            responses (dict): 各层的响应结果
            trace: 追踪对象
            nodes (list): 检索到的文档节点
            generation_span: 生成阶段的追踪span
        """
        try:
            # 计算时间和token
            generation_time = time.time() - start_time
            tokens_count = sum(len(response.split()) for response in responses.values())
            
            # 更新生成指标
            self.metrics["generation"].update({
                "total_calls": self.metrics["generation"]["total_calls"] + 1,
                "total_latency": self.metrics["generation"]["total_latency"] + generation_time,
                "success_count": self.metrics["generation"]["success_count"] + 1,
                "total_tokens": self.metrics["generation"]["total_tokens"] + tokens_count
            })
            
            # 计算平均值
            total_calls = self.metrics["generation"]["total_calls"]
            self.metrics["generation"].update({
                "avg_latency": self.metrics["generation"]["total_latency"] / total_calls,
                "success_rate": self.metrics["generation"]["success_count"] / total_calls,
                "avg_tokens": self.metrics["generation"]["total_tokens"] / total_calls
            })
            
            # 记录生成结果
            if generation_span:
                generation_span.update(
                    output={
                        "responses": responses,
                        "tokens": tokens_count,
                        "generation_time_ms": generation_time * 1000,
                        "sources_used": len(nodes)
                    }
                )
                generation_span.end()
            
            # 记录整体会话状态
            # total_time = time.time() - start_time
            # if trace:
            #     trace.update(
            #         metadata={
            #             "conversation_turns": len(self.conversations[self.current_conversation_id]) // 2,
            #             "total_time_ms": total_time * 1000,
            #             "status": "completed"
            #         }
            #     )
                
        except Exception as e:
            logging.error(f"Error updating metrics: {e}")
            if generation_span:
                generation_span.update(
                    status="error",
                    metadata={"error": str(e)}
                )
                generation_span.end()
            if trace:
                trace.update(
                    status="error",
                    metadata={
                        "error": str(e),
                        "error_type": type(e).__name__
                    }
                )
            self.metrics["generation"]["failure_count"] += 1
            raise

    def _detect_language(self, text):
        """检测文本语言"""
        # 简单实现，实际可使用langdetect等库
        if any('\u4e00' <= char <= '\u9fff' for char in text):
            return "zh"
        return "en"

    def _analyze_query(self, query):
        """分析查询意图和关键词"""
        # 简单实现，可扩展为更复杂的分析
        return {
            "keywords": [word for word in query.split() if len(word) > 1],
            "query_type": "informational" if "?" in query or "？" in query else "navigational",
            "complexity": "complex" if len(query) > 50 else "simple"
        }

    def _get_filters_for_query(self, query):
        """根据查询获取动态过滤器"""
        # 示例实现
        filters = {}
        if "pdf" in query.lower():
            filters["type"] = "pdf"
        return filters

    # 用于切换重构模式
    # def _determine_reconstruction_mode(self, query: str) -> str:
    #     """确定重构模式
        
    #     Args:
    #         query (str): 用户查询
            
    #     Returns:
    #         str: 重构模式，可能的值包括 "学术严谨"、"商业决策"、"大众传播"
    #     """
    #     keywords = {
    #         "学术严谨": ["研究", "论文", "证据", "分析", "理论"],
    #         "商业决策": ["决策", "战略", "方案", "计划", "业务"],
    #         "大众传播": ["介绍", "说明", "解释", "普及", "讲解"]
    #     }
        
    #     query_lower = query.lower()
    #     for mode, words in keywords.items():
    #         if any(word in query_lower for word in words):
    #             return mode
    #     return "学术严谨"  # 默认使用学术严谨模式

    def _select_prompt_template(self, query: str, nodes: list, layer: str = "L1") -> str:
        """
        根据查询、检索结果和层级选择合适的提示模板
        
        Args:
            query (str): 用户查询
            nodes (list): 检索到的文档节点
            layer (str): 处理层级，可选值为 "L1" 到 "L5"
        
        Returns:
            str: 处理后的提示词
        """
        try:
                
            # 获取对应层级的模板
            # layer_map = {
            #     "L1": "L1_extraction",
            #     "L2": "L2_conditions_analysis",
            #     "L3": "L3_solutions_exploration",
            #     "L4": "L4_solution_refinement",
            #     "L5": "L5_decision_optimization"
            # }
            layer_map = {}
            
            template_key = layer_map.get(layer, "L1_extraction")
            template = self.prompt_templates_for_strategy[template_key]["default"]
            
            # 处理chat格式的提示词
            if isinstance(template.prompt, list):
                # 构建上下文字符串
                context_str = "\n".join(node.text for node in nodes) if nodes else "无相关上下文"
                
                # 处理每个消息
                processed_messages = []
                for message in template.prompt:
                    content = message["content"]
                    # 替换变量
                    if "{query_str}" in content:
                        content = content.replace("{query_str}", query)
                    if "{context_str}" in content:
                        content = content.replace("{context_str}", context_str)
                    
                    processed_messages.append({
                        "role": message["role"],
                        "content": content
                    })
                
                # 将处理后的消息转换为字符串格式
                final_prompt = "\n\n".join([
                    f"{msg['role'].upper()}: {msg['content']}"
                    for msg in processed_messages
                ])
                
                return final_prompt
                
            else:
                # 处理传统字符串格式的提示词
                return template.prompt.replace("{query_str}", query).replace(
                    "{context_str}", 
                    "\n".join(node.text for node in nodes) if nodes else "无相关上下文"
                )
                
        except Exception as e:
            logging.error(f"Error selecting prompt template: {e}")
            # 返回一个基础提示词作为后备
            return f"""
            分析以下问题:
            {query}
            
            如果有相关上下文:
            {'\n'.join(node.text for node in nodes) if nodes else '无相关上下文'}
            
            请提供详细分析和建议。
            """
            
    def _get_or_create_langfuse_prompt(self, name, type, prompt, tags=None,):
        """获取或创建 Langfuse prompt 模板"""
        try:
            # 检查缓存
            if name in self.prompt_cache:
                return self.prompt_cache[name]

            # 直接创建 prompt
            prompt_obj = self.langfuse.create_prompt(
                name=name,
                type=type,  # 形参指定
                prompt=prompt,  # 传入列表形式的 prompt，包含 system 和 user 角色
                config={
                    "model": "deepseek-r1:32b",
                    "temperature": 0.7,
                    "supported_languages": ["en", "fr"],
                },
            )
            
            # 更新缓存
            self.prompt_cache[name] = prompt_obj
            
            return prompt_obj

        except Exception as e:
            logging.warning(f"Error creating Langfuse prompt '{name}': {e}")
            # 如果出错，返回一个本地的 Prompt 对象
            from collections import namedtuple
            LocalPrompt = namedtuple('LocalPrompt', ['prompt'])
            local_prompt = LocalPrompt(prompt=prompt)
            
            # 更新缓存
            self.prompt_cache[name] = local_prompt
            
            return local_prompt

    def _evaluate_response(self, query, response, nodes):
        """评估响应质量"""
        # 简单实现，可扩展为更复杂的评估
        context_text = " ".join([node.text for node in nodes])
        
        # 上下文相关性评分 (0-1)
        context_relevance = min(1.0, sum(1 for word in query.split() 
                                        if word.lower() in context_text.lower()) / 
                            max(1, len(query.split())))
        
        # 回答完整性评分 (0-1)
        answer_completeness = min(1.0, len(response) / 200)  # 简单启发式
        
        return {
            "context_relevance": context_relevance,
            "answer_completeness": answer_completeness,
            "has_citations": "[" in response and "]" in response,
            "response_length": len(response)
        }

    def setup_metrics_reporting(self):
        """设置定期指标上报"""
        # 这里可以设置定期将指标发送到监控系统
        # 例如每小时将指标发送到 Langfuse
        pass

    def get_conversation_history(self, conversation_id):
        """获取对话历史"""
        return self.conversations.get(conversation_id, [])

    def get_system_metrics(self):
        """获取系统指标"""
        return {
            "retrieval": {
                "success_rate": self.metrics["retrieval"]["success_rate"],
                "avg_latency": self.metrics["retrieval"]["avg_latency"],
                "total_calls": self.metrics["retrieval"]["total_calls"]
            },
            "generation": {
                "success_rate": self.metrics["generation"]["success_rate"],
                "avg_latency": self.metrics["generation"]["avg_latency"],
                "avg_tokens": self.metrics["generation"]["avg_tokens"],
                "total_calls": self.metrics["generation"]["total_calls"]
            },
            "response_quality": {
                "avg_context_relevance": sum(self.metrics["response_quality"]["context_relevance"]) / 
                                        max(1, len(self.metrics["response_quality"]["context_relevance"])),
                "avg_answer_completeness": sum(self.metrics["response_quality"]["answer_completeness"]) / 
                                        max(1, len(self.metrics["response_quality"]["answer_completeness"])),
                "avg_response_time": sum(self.metrics["response_quality"]["response_time"]) / 
                                    max(1, len(self.metrics["response_quality"]["response_time"]))
            }
        }

    def export_metrics_to_langfuse(self):
        """将指标导出到 Langfuse"""
        metrics = self.get_system_metrics()
        
        trace = self.langfuse.trace(
            name="system_metrics",
            metadata=metrics
        )
        
        trace.span(
            name="metrics_export",
            input={},
            output=metrics
        ).end()
    

class DocumentReader:
    """统一的文档读取器"""
    
    @staticmethod
    def is_empty_file(file_path: Path) -> bool:
        """检查文件是否为空"""
        return file_path.stat().st_size == 0

    @staticmethod
    def read_pdf(file_path: Path) -> List[Document]:
        """读取 PDF 文件"""
        try:
            if DocumentReader.is_empty_file(file_path):
                logging.warning(f"Skipping empty PDF file: {file_path}")
                return []
                
            doc = fitz.open(str(file_path))
            if len(doc) == 0:  # 检查PDF是否有页面
                logging.warning(f"PDF has no pages: {file_path}")
                doc.close()
                return []
                
            documents = []
            for page_num, page in enumerate(doc):
                text = page.get_text()
                if text.strip():  # 只处理非空页面
                    documents.append(Document(
                        text=text,
                        metadata={
                            "file_name": file_path.name,
                            "file_path": str(file_path.relative_to(file_path.parent.parent)),
                            "page": page_num + 1,
                            "type": "pdf"
                        }
                    ))
            
            doc.close()
            return documents
        except Exception as e:
            logging.error(f"Error reading PDF {file_path}: {e}")
            return []

    @staticmethod
    def read_excel(file_path: Path) -> List[Document]:
        """读取 Excel 文件"""
        try:
            if DocumentReader.is_empty_file(file_path):
                logging.warning(f"Skipping empty Excel file: {file_path}")
                return []
                
            excel_file = pd.ExcelFile(file_path)
            if not excel_file.sheet_names:  # 检查是否有工作表
                logging.warning(f"Excel file has no sheets: {file_path}")
                return []
                
            documents = []
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(excel_file, sheet_name=sheet_name)
                if not df.empty:  # 只处理非空工作表
                    text = f"Sheet: {sheet_name}\n" + df.to_markdown(index=False)
                    documents.append(Document(
                        text=text,
                        metadata={
                            "file_name": file_path.name,
                            "file_path": str(file_path.relative_to(file_path.parent.parent)),
                            "sheet": sheet_name,
                            "type": "excel"
                        }
                    ))
            
            return documents
        except Exception as e:
            logging.error(f"Error reading Excel {file_path}: {e}")
            return []

    @staticmethod
    def read_docx(file_path: Path) -> List[Document]:
        """读取 Word 文件"""
        try:
            if DocumentReader.is_empty_file(file_path):
                logging.warning(f"Skipping empty Word file: {file_path}")
                return []
                
            doc = DocxDocument(file_path)
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
            
            if not paragraphs:  # 检查是否有内容
                logging.warning(f"Word file has no content: {file_path}")
                return []
                
            return [Document(
                text="\n".join(paragraphs),
                metadata={
                    "file_name": file_path.name,
                    "file_path": str(file_path.relative_to(file_path.parent.parent)),
                    "type": "docx"
                }
            )]
        except Exception as e:
            logging.error(f"Error reading DOCX {file_path}: {e}")
            return []

    @staticmethod
    def read_text(file_path: Path) -> List[Document]:
        """读取文本文件"""
        try:
            if DocumentReader.is_empty_file(file_path):
                logging.warning(f"Skipping empty text file: {file_path}")
                return []
                
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read().strip()
                
            if not text:  # 检查是否有内容
                logging.warning(f"Text file is empty: {file_path}")
                return []
                
            return [Document(
                text=text,
                metadata={
                    "file_name": file_path.name,
                    "file_path": str(file_path.relative_to(file_path.parent.parent)),
                    "type": "text"
                }
            )]
        except UnicodeDecodeError:
            # 尝试使用其他编码
            try:
                with open(file_path, 'r', encoding='gbk') as f:
                    text = f.read().strip()
                if text:
                    return [Document(
                        text=text,
                        metadata={
                            "file_name": file_path.name,
                            "file_path": str(file_path.relative_to(file_path.parent.parent)),
                            "type": "text"
                        }
                    )]
            except Exception:
                logging.error(f"Error reading text file with GBK encoding: {file_path}")
                return []
        except Exception as e:
            logging.error(f"Error reading text file: {file_path}: {e}")
            return []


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


@csrf_exempt
def submitLLM_AIChatMessage_KN(request):
    """处理聊天请求"""
    try:
        data = json.loads(request.body)
        chat_text = data.get('message', '')
        conversation_id = data.get('conversationId', '')

        # 初始化决策树代理
        decision_tree_agent = DecisionTreeAgent(
            index=rag_system.index,  # 使用现有的索引
            langfuse_callback_handler=None  # 如果需要可以添加回调处理
        )

        async def async_generate_events():
            """异步生成 SSE 事件流"""
            try:
                # 1. 发送开始分析的通知
                yield f"data: {json.dumps({'phase': 'start', 'content': '开始多智能体分析...'})}\n\n"

                # 2. 获取决策树分析结果
                decision_result = await decision_tree_agent.get_decision_tree(chat_text)
                
                # 3. 处理分析步骤
                if 'steps' in decision_result:
                    for step in decision_result['steps']:
                        # 发送每个步骤的思考过程
                        yield f"data: {json.dumps({
                            'phase': 'thinking',
                            'content': {
                                'thought': step.get('thought', ''),
                                'tool': step.get('tool', ''),
                                'observation': step.get('observation', '')
                            }
                        })}\n\n"

                # 4. 处理最终结果
                if 'result' in decision_result:
                    # 如果是JSON格式
                    if decision_result.get('format') == 'json':
                        yield f"data: {json.dumps({
                            'phase': 'complete',
                            'content': {
                                'type': 'decision_tree',
                                'data': decision_result['result']
                            }
                        })}\n\n"
                    else:
                        # 如果是文本格式
                        yield f"data: {json.dumps({
                            'phase': 'complete',
                            'content': {
                                'type': 'text',
                                'data': decision_result['result']
                            }
                        })}\n\n"

                # 5. 如果有错误
                elif 'error' in decision_result:
                    error_message = {
                        'error': decision_result['error'],
                        'type': 'analysis_error'
                    }
                    yield f"data: {json.dumps(error_message)}\n\n"

                # 6. 发送完成标记
                yield f"data: {json.dumps({'content': '[DONE]'})}\n\n"

            except Exception as e:
                error_message = {
                    'error': str(e),
                    'type': 'stream_error'
                }
                logging.error(f"Error in streaming response: {e}")
                yield f"data: {json.dumps(error_message)}\n\n"

        def generate_events():
            """同步包装器"""
            async_gen = async_generate_events()
            while True:
                try:
                    item = async_to_sync(lambda: asyncio.ensure_future(async_gen.__anext__()))()
                    yield item
                except StopAsyncIteration:
                    break

        # 创建流式响应
        response = StreamingHttpResponse(
            generate_events(),
            content_type='text/event-stream'
        )
        
        # 设置响应头
        response['Cache-Control'] = 'no-cache'
        response['X-Accel-Buffering'] = 'no'
        response['Access-Control-Allow-Origin'] = '*'
        response['X-Conversation-ID'] = conversation_id
        
        return response
        
    except Exception as e:
        # 处理请求级别的错误
        error_response = {
            'error': str(e),
            'type': 'request_error'
        }
        print('行号', e.__traceback__.tb_lineno)
        print(e)
        return JsonResponse(error_response, status=500)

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
                    model="qwq:32b",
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


# 全局实例
rag_system = None

def initialize_rag_system():
    """初始化全局 RAG 系统实例"""
    global rag_system
    if rag_system is None:
        try:
            rag_system = EnhancedRAGSystem()
            logging.info("Global RAG system initialized")
        except Exception as e:
            logging.error(f"Failed to initialize global RAG system: {e}")
            raise

# 在应用启动时初始化
initialize_rag_system()
    
def format_conversation_history(history: list) -> str:
    return "\n".join(
        f"{'用户' if msg['role']=='user' else '助手'}: {msg['content']}" 
        for msg in history
    )
    



# @csrf_exempt
# def submitLLM_MakeStrategy_stream(request):
#     try:
#         data = request.POST
#         situation = data['strategy_text']
#         strategy_id = data.get('strategy_id')
        
#         # 生成会话ID
#         conversation_id = f"strategy_{strategy_id}_{int(time.time())}" if strategy_id else f"strategy_{int(time.time())}"
        
#         # 获取历史上下文
#         history = []
#         if conversation_id in context:
#             history = [f"{msg['role']}: {msg['content']}" for msg in context[conversation_id]]
        
#         # 构建系统提示词
#         system_prompt = """你是一个专业的战略分析师。你需要基于给定情况生成完整的策略树。
#         你必须严格按照JSON格式输出，每个节点都是一个独立的JSON对象。
#         除了JSON数据外，不要输出任何其他内容。"""
        
#         # 构建完整的提示词，包含历史记录
#         full_prompt = f"""
#         {system_prompt}

#         历史对话：
#         {''.join(history) if history else '无历史对话'}

#         基于以下情况，生成一个完整的策略树：

#         情况描述：
#         {situation}

#         输出格式要求：
#         1. 根节点（情况概述）：
#         {{"type": "root", "situation": "具体情况描述"}}

#         2. 状态节点（可能出现的情况）：
#         {{"type": "outcome", "data": {{
#             "id": "outcome_数字",
#             "condition": "具体状态描述",
#             "probability": 概率值  # 0到1之间的小数
#         }}}}

#         3. 策略节点（应对措施）：
#         {{"type": "strategy", "data": {{
#             "parent_id": "outcome_数字",
#             "strategy": "具体策略描述",
#             "effectiveness": 评分  # 1到10之间的整数
#         }}}}

#         4. 进度更新：
#         {{"type": "progress", "data": {{"percent": 进度值}}}}

#         要求：
#         1. 每个节点必须是完整且独立的JSON
#         2. 每个JSON对象后必须有换行符
#         3. 策略必须具体且可执行
#         4. 概率和评分必须合理
#         5. 描述必须专业、清晰、简洁

#         生成顺序：
#         1. 首先输出根节点
#         2. 依次输出状态节点
#         3. 为每个状态输出策略节点
#         4. 定期更新进度
#         """

#         # 保存当前用户输入到上下文
#         if conversation_id not in context:
#             context[conversation_id] = []
#         context[conversation_id].append({
#             "role": "user",
#             "content": situation
#         })

#         # 创建JSON验证器
#         def validate_json(text):
#             try:
#                 data = json.loads(text)
#                 # 验证必要字段
#                 if "type" not in data:
#                     return False, "Missing 'type' field"
#                 # 根据类型验证其他字段
#                 if data["type"] == "root" and "situation" not in data:
#                     return False, "Missing 'situation' in root node"
#                 elif data["type"] == "outcome" and "data" not in data:
#                     return False, "Missing 'data' in outcome node"
#                 elif data["type"] == "strategy" and "data" not in data:
#                     return False, "Missing 'data' in strategy node"
#                 return True, data
#             except json.JSONDecodeError:
#                 return False, "Invalid JSON format"

#         # 创建流式响应
#         def stream_response():
#             try:
#                 response = ollama.generate(
#                     model="qwen2.5:32b",
#                     prompt=full_prompt,  # 使用完整提示词
#                     stream=True
#                 )

#                 buffer = ""
#                 for chunk in response:
#                     if chunk.get('response'):
#                         print(chunk['response'],'chunk')
#                         current_chunk = chunk['response']
#                         buffer += current_chunk
                        
#                         # 尝试找到完整的JSON对象
#                         while '\n' in buffer:
#                             line, buffer = buffer.split('\n', 1)
#                             line = line.strip()
#                             if not line:
#                                 continue
                                
#                             # 验证JSON
#                             is_valid, result = validate_json(line)
#                             if is_valid:
#                                 yield f"data: {line}\n\n"
#                             else:
#                                 print(f"Invalid JSON: {result}")
#                                 continue

#                 # 处理最后的缓冲区
#                 if buffer.strip():
#                     is_valid, result = validate_json(buffer)
#                     if is_valid:
#                         yield f"data: {buffer}\n\n"

#                 # 保存助手回复到上下文
#                 context[conversation_id].append({
#                     "role": "assistant",
#                     "content": buffer.strip()
#                 })

#                 yield "data: [DONE]\n\n"

#             except Exception as e:
#                 error_msg = f"Error during strategy generation: {str(e)}"
#                 print(error_msg)
#                 yield f"data: {json.dumps({'type': 'error', 'message': error_msg}, ensure_ascii=False)}\n\n"

#         response = StreamingHttpResponse(
#             stream_response(),
#             content_type='text/event-stream'
#         )
        
#         response['X-Accel-Buffering'] = 'no'
#         response['Cache-Control'] = 'no-cache'
#         response['Access-Control-Allow-Origin'] = '*'
        
#         return response

#     except Exception as e:
#         return JsonResponse({
#             'status': 'error',
#             'message': str(e)
#         }, status=500)



class GetDecisionCom:
    def __init__(self, model_path='./models/bge-large-zh', storage_file='hbr_articles.json'):
        # 初始化向量化模型
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model path '{model_path}' does not exist.")
        
        self.vector_model = SentenceTransformer(model_path)  # 使用本地模型路径
        self.storage_file = storage_file
        self.logger = self.setup_logger()
        
        # 设置定时任务
        schedule.every().day.at("10:00").do(self.fetch_hbr_articles)

        # 初始化 FAISS 索引
        self.index = faiss.IndexFlatL2(768)  # 假设模型输出的向量维度为 768

    def setup_logger(self):
        """设置日志记录器"""
        logger = logging.getLogger('GetDecisionCom')
        logger.setLevel(logging.INFO)
        handler = logging.FileHandler('decision_com.log')
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        return logger

    def fetch_hbr_articles(self):
        """获取 HBR 文章并进行向量化"""
        try:
            # 指定目标页面
            url = "https://www.pwccn.com/zh/research-and-insights.html"
            response = requests.get(url)
            response.raise_for_status()  # 检查请求是否成功
            
            soup = BeautifulSoup(response.content, 'html.parser')
            articles = soup.find_all('article', class_='collection__item')  # 更新选择器以匹配 article 标签
            
            article_data = []
            
            for article in articles:
                # 提取链接
                link_tag = article.find('a', class_='collection__item-link')
                link = link_tag['ng-href'] if link_tag and 'ng-href' in link_tag.attrs else None  # 从 ng-href 属性中获取链接
                
                # 检查链接是否有效
                if link is None or link == "#":
                    print("无效链接，跳过该文章")
                    continue
                
                # 提取标题
                title_tag = article.find('h4', class_='regular collection__item-heading')
                title = title_tag.get_text(strip=True) if title_tag else "标题未找到"
                
                # 提取作者和摘要（如果有）
                author = "未知"  # 如果没有作者信息，可以设置为 "未知"
                summary_tag = article.find('p', class_='paragraph')
                summary = summary_tag.get_text(strip=True) if summary_tag else "摘要未找到"

                print('start get:', link, title, author, summary)
                
                # 访问每个文章的详细页面
                article_response = requests.get(link)
                article_response.raise_for_status()  # 检查请求是否成功
                
                article_soup = BeautifulSoup(article_response.content, 'html.parser')
                content = article_soup.find('div', class_='article-content')  # 假设内容在这个类中
                
                # 提取文章内容
                if content:
                    content_text = content.get_text(strip=True)
                else:
                    content_text = "内容未找到"
                
                # 存储文章数据
                article_data.append({
                    'title': title,
                    'link': link,
                    'author': author,
                    'summary': summary,
                    'content': content_text,  # 添加内容字段
                })
            
            # 将数据存储到文件中
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump(article_data, f, ensure_ascii=False, indent=4)
            
            self.logger.info(f"Fetched and stored {len(article_data)} articles.")
            
            # 向量化并存储
            self.vectorize_and_store(article_data)
        
        except requests.RequestException as e:
            self.logger.error(f"Request error: {e}")
        except Exception as e:
            self.logger.error(f"Error fetching articles: {e}")

    def vectorize_and_store(self, article_data):
        """向量化文章内容并存储到 FAISS 中"""
        try:
            # 提取内容进行向量化
            contents = [article['content'] for article in article_data]
            vectors = self.vector_model.encode(contents)  # 向量化
            
            # 将向量添加到 FAISS 索引
            self.index.add(np.array(vectors).astype('float32'))
            self.save_index()  # 保存索引到文件
            self.logger.info(f"Stored {len(vectors)} vectors in FAISS.")
        
        except Exception as e:
            self.logger.error(f"Error during vectorization and storage: {e}")

    def save_index(self, index_file='faiss_index.bin'):
        """保存 FAISS 索引到文件"""
        faiss.write_index(self.index, index_file)
        self.logger.info(f"FAISS index saved to {index_file}.")

    def load_index(self, index_file='faiss_index.bin'):
        """从文件加载 FAISS 索引"""
        self.index = faiss.read_index(index_file)
        self.logger.info(f"FAISS index loaded from {index_file}.")

    def run(self):
        """持续运行定时任务"""
        while True:
            schedule.run_pending()
            time.sleep(1)


decision_com = GetDecisionCom()
@csrf_exempt  # 允许跨站请求
def trigger_crawler(request):
    if request.method == "POST":
        try:
            decision_com.fetch_hbr_articles()  # 手动触发爬虫
            return JsonResponse({'status': 'success', 'message': '爬虫已成功触发！'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'error', 'message': '无效请求'}, status=400)

# ==============================================================================
# ✨ 行动：Odin's Eye —— 全新的、RESTful风格的API ✨
# ==============================================================================

@csrf_exempt
@require_http_methods(["GET"])
def list_strategy_sets(request):
    """获取所有策略集的列表。"""
    sets = StrategySet.objects.all().values('id', 'title', 'update_time')
    return JsonResponse(list(sets), safe=False)

@csrf_exempt
@require_http_methods(["POST"])
def create_strategy_set(request):
    """创建一个新的策略集，并自动为其生成一个“局势”根节点。"""
    try:
        data = json.loads(request.body)
        title = data.get('title')
        if not title:
            return JsonResponse({'error': '标题不能为空'}, status=400)

        with transaction.atomic():
            # 创建策略集
            new_set = StrategySet.objects.create(title=title)
            
            # 获取“局势”节点类型
            situation_type = StrategyNodeType.objects.get(name='局势')
            
            # 创建根节点
            StrategyNode.objects.create(
                strategy_set=new_set,
                parent=None,
                node_type=situation_type,
                content=title, # 根节点内容默认为标题
                position={'x': 250, 'y': 50}
            )
        return JsonResponse({'id': new_set.id, 'title': new_set.title}, status=201)
    except StrategyNodeType.DoesNotExist:
        return JsonResponse({'error': '未找到“局势”节点类型，请确保数据迁移已成功执行'}, status=500)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
@require_http_methods(["DELETE"])
def delete_strategy_set(request, set_id):
    """删除一个策略集及其所有节点。"""
    strategy_set = get_object_or_404(StrategySet, pk=set_id)
    strategy_set.delete()
    return JsonResponse({'status': 'success'}, status=204)


# --- API for StrategyNode and NodeType ---

@csrf_exempt
@require_http_methods(["GET"])
def list_strategy_nodes(request, set_id):
    """为React Flow获取一个策略集的所有节点和边。"""
    set_instance = get_object_or_404(StrategySet, pk=set_id)
    db_nodes = set_instance.nodes.all().select_related('node_type')

    react_flow_nodes = []
    edges = []

    for node in db_nodes:
        react_flow_nodes.append({
            'id': str(node.id),
            'type': 'custom',
            'position': node.position,
            'data': {
                'label': node.content,
                'node_type': node.node_type.name,
                'style': node.node_type.style,
                # ✨ 将权重数据传递给前端
                'importance': node.importance,
                'probability': node.probability,
            }
        })
        if node.parent_id:
            edges.append({
                'id': f"e{node.parent_id}-{node.id}",
                'source': str(node.parent_id),
                'target': str(node.id),
                'animated': True
            })
            
    return JsonResponse({'nodes': react_flow_nodes, 'edges': edges})

@csrf_exempt
@require_http_methods(["POST"])
def create_strategy_node(request):
    """创建一个新的策略节点。"""
    try:
        data = json.loads(request.body)
        set_id = data.get('strategy_set_id')
        parent_id = data.get('parent_id')
        node_type_id = data.get('node_type_id')
        content = data.get('content', '新节点')
        # 前端应提供一个建议的位置
        position = data.get('position', {'x': 100, 'y': 100})
        
        node = StrategyNode.objects.create(
            strategy_set_id=set_id,
            parent_id=parent_id,
            node_type_id=node_type_id,
            content=content,
            position=position
        )
        # 返回新创建的节点信息，以便前端立即更新
        return JsonResponse({'id': node.id}, status=201)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def update_strategy_node(request, node_id):
    """更新一个节点的内容、位置、重要度或概率。"""
    try:
        node = get_object_or_404(StrategyNode, pk=node_id)
        data = json.loads(request.body)
        
        if 'content' in data:
            node.content = data['content']
        if 'position' in data:
            node.position = data['position']
        if 'node_type_id' in data:
            node.node_type_id = data['node_type_id']
        # ✨ 让API能够理解新的指令
        if 'importance' in data:
            node.importance = data['importance']
        if 'probability' in data:
            node.probability = data['probability']

        node.save()
        return JsonResponse({'status': 'success'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@csrf_exempt
@require_http_methods(["DELETE"])
def delete_strategy_node(request, node_id):
    """删除一个节点（及其所有子节点）。"""
    node = get_object_or_404(StrategyNode, pk=node_id)
    node.delete() # 'on_delete=CASCADE' 将处理所有子节点的删除
    return JsonResponse({'status': 'success'}, status=204)

@csrf_exempt
@require_http_methods(["GET"])
def list_node_types(request):
    """获取所有可用的节点类型列表。"""
    types = StrategyNodeType.objects.all().values('id', 'name', 'style')
    return JsonResponse(list(types), safe=False)

# ==============================================================================
# ✨ 星辰级API矩阵 - 高级节点操作增强 ✨
# ==============================================================================

@csrf_exempt
@require_http_methods(["GET"])
def get_strategy_node_detail(request, node_id):
    """获取节点的完整详细信息，包括关联的知识卡片和外部链接。"""
    try:
        node = get_object_or_404(StrategyNode, pk=node_id)
        
        # 构建完整的节点信息
        node_detail = {
            'id': node.id,
            'content': node.content,
            'node_type': {
                'id': node.node_type.id,
                'name': node.node_type.name,
                'style': node.node_type.style
            },
            'importance': node.importance,
            'probability': node.probability,
            'position': node.position,
            'parent_id': node.parent_id,
            'strategy_set': {
                'id': node.strategy_set.id,
                'title': node.strategy_set.title
            },
            # 关联的知识卡片
            'knowledge_cards': [
                {
                    'id': card.id,
                    'title': card.title,
                    'card_type': card.card_type,
                    'create_time': card.create_time.isoformat()
                }
                for card in node.linked_knowledge_cards.all()
            ],
            # 外部链接
            'external_links': node.external_links,
            'create_time': node.create_time.isoformat(),
            'update_time': node.update_time.isoformat(),
            
            # 子节点统计
            'children_count': node.children.count(),
            'children_summary': {
                node_type.name: node.children.filter(node_type=node_type).count()
                for node_type in StrategyNodeType.objects.all()
            }
        }
        
        return JsonResponse({
            'status': 'success',
            'data': node_detail
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def batch_update_nodes(request):
    """批量更新多个节点的属性 - 用于大规模编辑操作。"""
    try:
        data = json.loads(request.body)
        updates = data.get('updates', [])
        
        if not updates:
            return JsonResponse({'error': '没有提供更新数据'}, status=400)
        
        updated_nodes = []
        
        with transaction.atomic():
            for update in updates:
                node_id = update.get('id')
                if not node_id:
                    continue
                    
                try:
                    node = StrategyNode.objects.get(pk=node_id)
                    
                    # 更新各个字段
                    if 'content' in update:
                        node.content = update['content']
                    if 'importance' in update:
                        node.importance = update['importance']
                    if 'probability' in update:
                        node.probability = update['probability']
                    if 'node_type_id' in update:
                        node.node_type_id = update['node_type_id']
                    if 'position' in update:
                        node.position = update['position']
                    
                    node.save()
                    updated_nodes.append(node_id)
                    
                except StrategyNode.DoesNotExist:
                    continue
        
        return JsonResponse({
            'status': 'success',
            'updated_count': len(updated_nodes),
            'updated_nodes': updated_nodes
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def duplicate_node_subtree(request, node_id):
    """复制一个节点及其整个子树 - 用于快速创建相似的策略分支。"""
    try:
        data = json.loads(request.body)
        target_parent_id = data.get('target_parent_id')
        new_position = data.get('position', {'x': 100, 'y': 100})
        
        source_node = get_object_or_404(StrategyNode, pk=node_id)
        
        def duplicate_node_recursive(original_node, new_parent=None, position_offset=(0, 0)):
            """递归复制节点及其子节点"""
            # 创建新节点
            new_node = StrategyNode.objects.create(
                strategy_set=original_node.strategy_set,
                parent_id=new_parent.id if new_parent else target_parent_id,
                node_type=original_node.node_type,
                content=f"{original_node.content} (副本)",
                importance=original_node.importance,
                probability=original_node.probability,
                position={
                    'x': original_node.position['x'] + position_offset[0],
                    'y': original_node.position['y'] + position_offset[1]
                },
                external_links=original_node.external_links.copy() if original_node.external_links else {}
            )
            
            # 复制关联的知识卡片
            new_node.linked_knowledge_cards.set(original_node.linked_knowledge_cards.all())
            
            # 递归复制子节点
            for child in original_node.children.all():
                duplicate_node_recursive(child, new_node, position_offset)
            
            return new_node
        
        with transaction.atomic():
            new_root = duplicate_node_recursive(
                source_node, 
                position_offset=(50, 50)  # 稍微偏移位置避免重叠
            )
        
        return JsonResponse({
            'status': 'success',
            'new_node_id': new_root.id,
            'message': '节点树复制成功'
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def link_knowledge_cards(request, node_id):
    """为节点关联知识卡片。"""
    try:
        data = json.loads(request.body)
        card_ids = data.get('card_ids', [])
        action = data.get('action', 'add')  # 'add' 或 'remove'
        
        node = get_object_or_404(StrategyNode, pk=node_id)
        
        if action == 'add':
            # 添加关联
            valid_cards = KnowledgeCard.objects.filter(id__in=card_ids)
            node.linked_knowledge_cards.add(*valid_cards)
            message = f'成功关联 {len(valid_cards)} 个知识卡片'
        elif action == 'remove':
            # 移除关联
            node.linked_knowledge_cards.remove(*card_ids)
            message = f'成功移除 {len(card_ids)} 个知识卡片关联'
        else:
            return JsonResponse({'error': '无效的操作类型'}, status=400)
        
        # 返回更新后的关联列表
        linked_cards = [
            {
                'id': card.id,
                'title': card.title,
                'card_type': card.card_type
            }
            for card in node.linked_knowledge_cards.all()
        ]
        
        return JsonResponse({
            'status': 'success',
            'message': message,
            'linked_cards': linked_cards
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def update_external_links(request, node_id):
    """更新节点的外部链接集合。"""
    try:
        data = json.loads(request.body)
        external_links = data.get('external_links', {})
        
        node = get_object_or_404(StrategyNode, pk=node_id)
        
        # 验证链接格式
        if not isinstance(external_links, dict):
            return JsonResponse({'error': '外部链接必须是字典格式'}, status=400)
        
        # 可以在这里添加URL验证逻辑
        for link_name, link_data in external_links.items():
            if not isinstance(link_data, dict) or 'url' not in link_data:
                return JsonResponse({'error': f'链接 "{link_name}" 格式无效'}, status=400)
        
        node.external_links = external_links
        node.save()
        
        return JsonResponse({
            'status': 'success',
            'message': '外部链接更新成功',
            'external_links': node.external_links
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@csrf_exempt
@require_http_methods(["GET"])
def get_node_statistics(request, set_id):
    """获取策略集的统计信息和分析数据。"""
    try:
        strategy_set = get_object_or_404(StrategySet, pk=set_id)
        nodes = strategy_set.nodes.all()
        
        # 基础统计
        total_nodes = nodes.count()
        
        # 按类型统计
        type_stats = {}
        for node_type in StrategyNodeType.objects.all():
            count = nodes.filter(node_type=node_type).count()
            type_stats[node_type.name] = {
                'count': count,
                'percentage': round((count / total_nodes * 100), 2) if total_nodes > 0 else 0
            }
        
        # 重要度分布
        importance_stats = {}
        for i in range(1, 5):  # 1-4级重要度
            count = nodes.filter(importance=i).count()
            importance_stats[f'level_{i}'] = {
                'count': count,
                'percentage': round((count / total_nodes * 100), 2) if total_nodes > 0 else 0
            }
        
        # 概率分布统计
        probability_ranges = [
            (0, 0.25, 'low'),
            (0.25, 0.5, 'medium_low'), 
            (0.5, 0.75, 'medium_high'),
            (0.75, 1.0, 'high')
        ]
        
        probability_stats = {}
        for min_prob, max_prob, label in probability_ranges:
            count = nodes.filter(
                probability__gte=min_prob,
                probability__lt=max_prob if max_prob < 1.0 else 1.01
            ).count()
            probability_stats[label] = {
                'count': count,
                'percentage': round((count / total_nodes * 100), 2) if total_nodes > 0 else 0,
                'range': f'{int(min_prob*100)}-{int(max_prob*100)}%'
            }
        
        # 深度统计
        max_depth = 0
        def calculate_depth(node, depth=0):
            nonlocal max_depth
            max_depth = max(max_depth, depth)
            for child in node.children.all():
                calculate_depth(child, depth + 1)
        
        root_nodes = nodes.filter(parent=None)
        for root in root_nodes:
            calculate_depth(root)
        
        # 知识卡片关联统计
        nodes_with_knowledge = nodes.exclude(linked_knowledge_cards=None).count()
        knowledge_coverage = round((nodes_with_knowledge / total_nodes * 100), 2) if total_nodes > 0 else 0
        
        return JsonResponse({
            'status': 'success',
            'data': {
                'basic_stats': {
                    'total_nodes': total_nodes,
                    'max_depth': max_depth,
                    'root_nodes_count': root_nodes.count()
                },
                'type_distribution': type_stats,
                'importance_distribution': importance_stats,
                'probability_distribution': probability_stats,
                'knowledge_integration': {
                    'nodes_with_knowledge': nodes_with_knowledge,
                    'coverage_percentage': knowledge_coverage
                },
                'strategy_set_info': {
                    'id': strategy_set.id,
                    'title': strategy_set.title,
                    'last_updated': strategy_set.update_time.isoformat()
                }
            }
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def export_strategy_set(request, set_id):
    """导出策略集为JSON格式，用于备份或迁移。"""
    try:
        data = json.loads(request.body)
        include_knowledge = data.get('include_knowledge', False)
        include_positions = data.get('include_positions', True)
        
        strategy_set = get_object_or_404(StrategySet, pk=set_id)
        nodes = strategy_set.nodes.all().select_related('node_type')
        
        # 构建导出数据结构
        export_data = {
            'strategy_set': {
                'title': strategy_set.title,
                'created_time': strategy_set.create_time.isoformat(),
                'updated_time': strategy_set.update_time.isoformat()
            },
            'node_types': [
                {
                    'id': nt.id,
                    'name': nt.name,
                    'style': nt.style
                }
                for nt in StrategyNodeType.objects.all()
            ],
            'nodes': [],
            'metadata': {
                'export_time': timezone.now().isoformat(),
                'total_nodes': nodes.count(),
                'version': '1.0'
            }
        }
        
        # 导出节点数据
        for node in nodes:
            node_data = {
                'id': node.id,
                'content': node.content,
                'node_type_id': node.node_type.id,
                'parent_id': node.parent_id,
                'importance': node.importance,
                'probability': node.probability,
                'external_links': node.external_links
            }
            
            if include_positions:
                node_data['position'] = node.position
            
            if include_knowledge:
                node_data['linked_knowledge_cards'] = [
                    {
                        'id': card.id,
                        'title': card.title,
                        'card_type': card.card_type
                    }
                    for card in node.linked_knowledge_cards.all()
                ]
            
            export_data['nodes'].append(node_data)
        
        return JsonResponse({
            'status': 'success',
            'data': export_data,
            'filename': f"strategy_set_{set_id}_{timezone.now().strftime('%Y%m%d_%H%M%S')}.json"
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@csrf_exempt  
@require_http_methods(["POST"])
def search_nodes(request):
    """智能搜索策略节点 - 支持内容、类型、重要度等多维度搜索。"""
    try:
        data = json.loads(request.body)
        
        query = data.get('query', '').strip()
        strategy_set_id = data.get('strategy_set_id')
        node_type_ids = data.get('node_type_ids', [])
        importance_levels = data.get('importance_levels', [])
        min_probability = data.get('min_probability', 0)
        max_probability = data.get('max_probability', 1)
        
        # 基础查询
        nodes = StrategyNode.objects.all()
        
        if strategy_set_id:
            nodes = nodes.filter(strategy_set_id=strategy_set_id)
        
        # 文本搜索
        if query:
            nodes = nodes.filter(content__icontains=query)
        
        # 类型过滤
        if node_type_ids:
            nodes = nodes.filter(node_type_id__in=node_type_ids)
        
        # 重要度过滤
        if importance_levels:
            nodes = nodes.filter(importance__in=importance_levels)
        
        # 概率范围过滤
        nodes = nodes.filter(
            probability__gte=min_probability,
            probability__lte=max_probability
        )
        
        # 构建搜索结果
        results = []
        for node in nodes.select_related('node_type', 'strategy_set')[:50]:  # 限制结果数量
            results.append({
                'id': node.id,
                'content': node.content,
                'node_type': node.node_type.name,
                'importance': node.importance,
                'probability': node.probability,
                'strategy_set': {
                    'id': node.strategy_set.id,
                    'title': node.strategy_set.title
                },
                'parent_id': node.parent_id,
                'children_count': node.children.count()
            })
        
        return JsonResponse({
            'status': 'success',
            'results': results,
            'total_count': len(results),
            'query_info': {
                'query': query,
                'filters_applied': {
                    'node_types': bool(node_type_ids),
                    'importance': bool(importance_levels),
                    'probability_range': min_probability > 0 or max_probability < 1
                }
            }
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)