from django.test import TestCase
from models import DailyPerformance_old
import openpyxl as pyx
# Create your tests here.

def trans_excl():
	wb = pyx.load_workbook('trans_excl.xlsx')
	sheets = list(wb['Sheet1'].rows)
	for i in sheets:
		sleep = i[0].value
		work = i[1].value
		leapro = i[2].value
		lea = i[3].value
		eat = i[4].value
		MBM = i[5].value
		flowability = i[6].value
		foodstuff = i[7].value
		store = i[8].value
		traffic = i[9].value
		income = i[10].value
		up = i[11].value
		down = i[12].value
		date = i[13].value

		print(date)
		print(type(date))
		op = DailyPerformance_old.objects.create(
			date = date,\
			sleep = sleep,\
			work = work,\
			leapro = leapro,\
			lea = lea,\
			eat = eat,\
			MBM = MBM,\
			flowability = flowability,\
			foodstuff = foodstuff,\
			store = store,\
			traffic = traffic,\
			income = income,\
			up = up,\
			down = down
		)
		break

trans_excl()