# 此文件的路径：Aspire/migrations/XXXX_create_default_node_types.py
from django.db import migrations

def create_default_node_types(apps, schema_editor):
    StrategyNodeType = apps.get_model('Aspire', 'StrategyNodeType')
    StrategyNodeType.objects.bulk_create([
        StrategyNodeType(name='局势', style={'color': '#dc3545', 'icon': 'bi-flag-fill', 'backgroundColor': '#2c1d1f'}),
        StrategyNodeType(name='处境', style={'color': '#ffc107', 'icon': 'bi-signpost-split-fill', 'backgroundColor': '#2e291b'}),
        StrategyNodeType(name='对策', style={'color': '#0d6efd', 'icon': 'bi-shield-check', 'backgroundColor': '#1c2533'}),
    ])

def reverse_func(apps, schema_editor):
    StrategyNodeType = apps.get_model('Aspire', 'StrategyNodeType')
    StrategyNodeType.objects.filter(name__in=['局势', '处境', '对策']).delete()

class Migration(migrations.Migration):

    dependencies = [
        # ✨ 核心修正：将这里的文件名替换为您在第1步中记下的那个文件名！
        ('Aspire', '0005_strategynode_strategynodetype_strategyset_and_more'), 
    ]

    operations = [
        migrations.RunPython(create_default_node_types, reverse_func),
    ]