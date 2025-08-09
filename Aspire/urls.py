from django.conf.urls import include
from django.urls import re_path as url
from . import views
from django.conf import settings
from django.conf.urls.static import static

app_name = 'Aspire'

urlpatterns = [
    url(r'Parliament/', views.Parliament,name='Parliament'),
    # --- 策略集 (Strategy Sets) ---
    url(r'strategy-sets/$', views.list_strategy_sets, name='list_strategy_sets'),
    url(r'strategy-sets/create/$', views.create_strategy_set, name='create_strategy_set'),
    url(r'strategy-sets/(?P<set_id>\d+)/delete/$', views.delete_strategy_set, name='delete_strategy_set'),
    
    # --- 策略节点 (Strategy Nodes) ---
    url(r'strategy-sets/(?P<set_id>\d+)/nodes/$', views.list_strategy_nodes, name='list_strategy_nodes'),
    url(r'strategy-nodes/create/$', views.create_strategy_node, name='create_strategy_node'),
    url(r'strategy-nodes/(?P<node_id>\d+)/update/$', views.update_strategy_node, name='update_strategy_node'),
    url(r'strategy-nodes/(?P<node_id>\d+)/delete/$', views.delete_strategy_node, name='delete_strategy_node'),

    # --- 节点类型 (Node Types) ---
    url(r'strategy-node-types/$', views.list_node_types, name='list_node_types'),
    # --- 高级节点操作 API ---
    url(r'strategy-nodes/(?P<node_id>\d+)/detail/$', views.get_strategy_node_detail, name='get_strategy_node_detail'),
    url(r'strategy-nodes/batch-update/$', views.batch_update_nodes, name='batch_update_nodes'),
    url(r'strategy-nodes/(?P<node_id>\d+)/duplicate/$', views.duplicate_node_subtree, name='duplicate_node_subtree'),
    url(r'strategy-nodes/(?P<node_id>\d+)/knowledge-cards/$', views.link_knowledge_cards, name='link_knowledge_cards'),
    url(r'strategy-nodes/(?P<node_id>\d+)/external-links/$', views.update_external_links, name='update_external_links'),
    
    # --- 分析和统计 API ---
    url(r'strategy-sets/(?P<set_id>\d+)/statistics/$', views.get_node_statistics, name='get_node_statistics'),
    url(r'strategy-sets/(?P<set_id>\d+)/export/$', views.export_strategy_set, name='export_strategy_set'),
    
    # --- 搜索 API ---
    url(r'strategy-nodes/search/$', views.search_nodes, name='search_nodes'),

    # url(r'StrategyView/(\d+)/', views.StrategyView,name='StrategyView'),
    # url(r'CreateStrategy/', views.CreateStrategy,name='CreateStrategy'),
    # url(r'GetSituationlist_for_strategy/', views.GetSituationlist_for_strategy,name='GetSituationlist_for_strategy'),
    # url(r'SaveSituationNode/', views.SaveSituationNode,name='SaveSituationNode'),
    # url(r'ChangeNodeType/', views.ChangeNodeType,name='ChangeNodeType'),
    # url(r'UpdateSituationContent/', views.UpdateSituationContent,name='UpdateSituationContent'),
    # url(r'UpdateSituationGroup/', views.UpdateSituationGroup,name='UpdateSituationGroup'),
    # url(r'DeleteSituationGroup/', views.DeleteSituationGroup,name='DeleteSituationGroup'),
    # url(r'DeleteSituation/', views.DeleteSituation,name='DeleteSituation'),
    # url(r'GetAllStrategy_for_cons/', views.GetAllStrategy_for_cons,name='GetAllStrategy_for_cons'),
    url(r'SimulationView/', views.SimulationView,name='SimulationView'),
    # url(r'TableStrategy_for_cons/', views.TableStrategy_for_cons,name='TableStrategy_for_cons'),
    # url(r'GetStrategyNode/(\d+)/', views.GetStrategyNode,name='GetStrategyNode'),
    # url(r'SaveStrategyNode/', views.SaveStrategyNode,name='SaveStrategyNode'),
    # url(r'GetNodeFileInfo/(\d+)/', views.GetNodeFileInfo,name='GetNodeFileInfo'),
    # url(r'GetStrategySets/', views.GetStrategySets,name='GetStrategySets'),
    # url(r'GetStrategySituations/', views.GetStrategySituations,name='GetStrategySituations'),

    url(r'submitLLM_MakeStrategy/', views.submitLLM_MakeStrategy,name='submitLLM_MakeStrategy'),
    url(r'submitLLM_MakeStrategy_stream/', views.submitLLM_MakeStrategy_stream,name='submitLLM_MakeStrategy_stream'),

    url(r'RealTimeView/', views.RealTimeView,name='RealTimeView'),
    url(r'CreateCategory/', views.CreateCategory,name='CreateCategory'),
    url(r'GetCategories/', views.GetCategories,name='GetCategories'),
    url(r'GetCategory/(\d+)/', views.GetCategory,name='GetCategory'),
    url(r'DeleteCategory/', views.DeleteCategory,name='DeleteCategory'),
    url(r'EditCategory/', views.EditCategory,name='EditCategory'),
    url(r'GetFiles/', views.GetFiles,name='GetFiles'),
    url(r'UploadFile/', views.UploadFile,name='UploadFile'),
    url(r'DownloadFile/', views.DownloadFile,name='DownloadFile'),
    url(r'DeleteFile/', views.DeleteFile,name='DeleteFile'),
    url(r'GetFileContent/', views.GetFileContent, name='GetFileContent'), # ✨ 新增航线

    
    
    url(r'KnowLedgeView/', views.KnowLedgeView,name='KnowLedgeView'),
    url(r'GetKnowledgepages/', views.GetKnowledgepages,name='GetKnowledgepages'),
    url(r'CreateKnowledgepage/', views.CreateKnowledgepage,name='CreateKnowledgepage'),
    url(r'UpdateKnowledgepage/(\d+)/', views.UpdateKnowledgepage,name='UpdateKnowledgepage'),
    url(r'GetKnowledgePageContent/(\d+)/', views.GetKnowledgePageContent,name='GetKnowledgePageContent'),
    url(r'DeleteKnowledgepage/', views.DeleteKnowledgepage, name='DeleteKnowledgepage'),
    url(r'GetKnowledgePageContent/', views.GetKnowledgePageContent, name='GetKnowledgePageContent'),
    url(r'UpdateKnowledgePageContent/', views.UpdateKnowledgePageContent, name='UpdateKnowledgePageContent'),

    url(r'submitLLM_AIChatMessage_KN/', views.submitLLM_AIChatMessage_KN,name='submitLLM_AIChatMessage_KN'),
    url(r'trigger-crawler/', views.trigger_crawler,name='trigger-crawler'),

    # ✨ 全新的、为“卡片”设计的专属航线 ✨
    # 获取一个卷宗下的所有卡片
    url(r'pages/(?P<page_id>\d+)/cards/', views.get_cards_for_page, name='get_cards_for_page'),
    # 创建一张新卡片
    url(r'cards/create/', views.create_card, name='create_card'),
    # 更新一张卡片
    url(r'cards/(?P<card_id>\d+)/update/', views.update_card, name='update_card'),
    # 删除一张卡片
    url(r'cards/(?P<card_id>\d+)/delete/', views.delete_card, name='delete_card'),
    url(r'cards/fetch-link-metadata/', views.fetch_link_metadata, name='fetch_link_metadata'),
    url(r'cards/create-file/', views.create_file_card, name='create_file_card'),
    url(r'^media/knowledge_files/(?P<file_path>.+)$', views.serve_knowledge_file, name='serve_knowledge_file'),
    # ✨ 新增航线：用于轮询任务状态
    url(r'tasks/(?P<task_id>\d+)/status/', views.get_task_status, name='get_task_status'),
    url(r'cards/create-file/', views.create_file_card, name='create_file_card'),


]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)