from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator # ✨ 引入验证器
import uuid

class FileCategory(models.Model):
    ID = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    dir_name = models.CharField(max_length=100)
    dir_icon = models.CharField(max_length=50, default='bi-folder')
    dir_describe = models.TextField(blank=True)
    dir_path = models.CharField(max_length=255)
    dir_file_count = models.IntegerField(default=0)
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'FileCategory'

class FileInfo(models.Model):
    ID = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    categoryID = models.ForeignKey(FileCategory, on_delete=models.CASCADE)
    file_name = models.CharField(max_length=255)
    file_type = models.CharField(max_length=50)
    file_size = models.BigIntegerField()
    file_path = models.CharField(max_length=255)
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'FileInfo'

class KnowledgePage(models.Model):
    """
    这不再是一个页面，而是一个“卷宗夹”或“画布”.
    它本身不存储内容，只作为卡片的容器。
    """
    ID = models.AutoField(primary_key=True)
    parent_page = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True, 
        blank=True,
        related_name='children'
    )
    title = models.CharField(max_length=200, verbose_name='卷宗标题')
    # 核心变化：移除了 content 字段！
    # content = models.TextField(blank=True, null=True, verbose_name='页面内容')

    create_time = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    last_modified = models.DateTimeField(auto_now=True, verbose_name='最后修改时间')

    class Meta:
        db_table = 'KnowledgePage'
        ordering = ['create_time']

    def __str__(self):
        return self.title

class KnowledgeCard(models.Model):
    """
    这，是知识的原子，是我们思想的“乐高积木”。
    """
    CARD_TYPE_CHOICES = [
        ('text', '富文本'),
        ('link', '链接摘要'),
        ('file', '文件构件'),
    ]

    ID = models.AutoField(primary_key=True)
    # 每一张卡片，都必须属于一个“卷宗夹”
    page = models.ForeignKey(
        KnowledgePage,
        on_delete=models.CASCADE,
        related_name='cards' # 允许我们通过 page.cards 访问所有卡片
    )
    card_type = models.CharField(
        max_length=10,
        choices=CARD_TYPE_CHOICES,
        default='text'
    )
    # 一个灵活的字段，用于存储卡片的数据。
    # 对于文本卡片，是HTML；对于链接，可以是JSON。
    content = models.TextField(blank=True, null=True)
    file = models.FileField(upload_to='knowledge_files/', blank=True, null=True, max_length=500)
    # 决定卡片在卷宗中的显示顺序
    order = models.IntegerField(default=0, help_text="卡片在页面中的排序")

    create_time = models.DateTimeField(auto_now_add=True)
    last_modified = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'KnowledgeCard'
        # 确保卡片按我们指定的顺序排列
        ordering = ['order', 'create_time']

    def __str__(self):
        return f"Card {self.ID} ({self.get_card_type_display()}) on Page {self.page.title}"

# ✨ 新增：异步任务模型，我们的“任务档案室”
class AsyncTask(models.Model):
    STATUS_CHOICES = [
        ('pending', '待处理'),
        ('in_progress', '处理中'),
        ('success', '成功'),
        ('failed', '失败'),
    ]
    id = models.AutoField(primary_key=True)
    task_type = models.CharField(max_length=50, default='link_extraction')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payload = models.JSONField(help_text="任务所需的数据，例如URL")
    result = models.JSONField(null=True, blank=True, help_text="任务成功或失败的结果")
    page = models.ForeignKey(KnowledgePage, on_delete=models.CASCADE, related_name='tasks', help_text="任务最终归属的页面")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'AsyncTask'
        ordering = ['-created_at']

 
class StrategySet(models.Model):
    """
    策略集 (旧称 Strategy)。这是一个“沙盘”或“推演”的容器。
    例如：“A公司收购B公司”。
    """
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=255, help_text="策略集的标题")
    # 我们可以根据需要添加描述、状态等字段
    # description = models.TextField(blank=True, null=True)
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'StrategySet'
        ordering = ['-update_time']

    def __str__(self):
        return self.title


class StrategyNodeType(models.Model):
    """
    策略节点的“类型”。例如：“局势”、“处境”、“对策”。
    这允许我们（以及未来的AI）自定义节点的行为和外观。
    """
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100, unique=True, help_text="节点类型的名称")
    style = models.JSONField(default=dict, help_text="节点的样式定义，例如颜色、图标")

    class Meta:
        db_table = 'StrategyNodeType'

    def __str__(self):
        return self.name


class StrategyNode(models.Model):
    """
    统一的策略节点。它是我们“思想殿堂”中的每一块基石。
    """
    id = models.AutoField(primary_key=True)
    strategy_set = models.ForeignKey(StrategySet, on_delete=models.CASCADE, related_name='nodes', help_text="此节点所属的策略集")
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children', help_text="父节点，用于构建树状结构")
    node_type = models.ForeignKey(StrategyNodeType, on_delete=models.PROTECT, related_name='nodes', help_text="节点的类型")
    content = models.TextField(blank=True, help_text="节点的主要内容")
    position = models.JSONField(default=dict, help_text="节点在画布上的(x, y)坐标")
    create_time = models.DateTimeField(auto_now_add=True)
    update_time = models.DateTimeField(auto_now=True)

    # ✨ 核心升级：为节点注入“权重”和“概率” ✨
    IMPORTANCE_CHOICES = [
        (1, '低'),
        (2, '中'),
        (3, '高'),
        (4, '关键'),
    ]
    importance = models.IntegerField(
        choices=IMPORTANCE_CHOICES,
        default=2, # 默认“中”等重要度
        help_text="节点的重要性"
    )
    probability = models.FloatField(
        default=50.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text="此情景发生的概率（0-100）"
    )
    # 链接到知识库的卡片 (多对多关系)
    linked_knowledge_cards = models.ManyToManyField(KnowledgeCard, blank=True, related_name='strategy_nodes')
    # 存储AI搜索的外部链接 (JSON格式，可存储多个)
    external_links = models.JSONField(default=list, blank=True, help_text="AI搜索的外部信息来源链接")

    class Meta:
        db_table = 'StrategyNode'
        ordering = ['create_time']

    def __str__(self):
        return f"Node {self.id} ({self.node_type.name}) in {self.strategy_set.title}"
        