import unittest
from time import sleep
from ddt import ddt, data, unpack
from common.WebHTMLTestRunner import HTMLTestRunner
from common.casebase import BaseTestCase
from locators.page_calc import calc_page
from common.casedata import read_casedata

cases=read_casedata('web_calc.xlsx', ['用例编号', '用例标题', '进入页面预期', '加数1', '加数2', '输入数据后页面预期', '计算后弹窗预期', '计算后页面预期'])
# cases=[cases[0], cases[1], cases[2]]
# print(cases)
@ddt
class Calc(BaseTestCase):
    @data(*cases)
    @unpack
    def test_calc(self, case_info, pre_input_msg, num1, num2, after_input_msg, alert_yuqi, after_jisuan_yuqi):
        # 打开网页后检查页面
        yuqi1 = pre_input_msg.replace('空字符串', '').split(';')
        shiji1 = [self.get_text(calc_page, '加数1'), self.get_text(calc_page, '加数1错误消息'), self.get_text(calc_page, '加数2'), self.get_text(calc_page, '加数2错误消息'), self.get_text(calc_page, '和')]
        self.check_equal(case_info, '===打开网页后，检查加数1文本框、加数1错误信息、加数2文本框、加数2错误信息、和文本框', shiji1, yuqi1)
        # 输入数据
        sleep(3)
        self.input_text(calc_page, '加数1', str(num1))
        self.input_text(calc_page, '加数2', str(num2))
        # 输入数据后，检页面查错误信息
        sleep(1)
        yuqi2 = after_input_msg.replace('空字符串', '').split(';')
        shiji2 = [self.get_text(calc_page, '加数1'), self.get_text(calc_page, '加数1错误消息'), self.get_text(calc_page, '加数2'), self.get_text(calc_page, '加数2错误消息'), self.get_text(calc_page, '和')]
        self.check_equal(case_info, '===输入数据后，检查加数1文本框、加数1错误信息、加数2文本框、加数2错误信息、和文本框', shiji2, yuqi2)
        # 点击计算
        self.click(calc_page, '计算')
        sleep(1)
        # 点击计算后，检查页面内容
        yuqi3 = after_jisuan_yuqi.replace('空字符串', '').split(';')
        self.check_alert(case_info, '点击计算后，检查错误弹窗内容', alert_yuqi)
        shiji3 = [self.get_text(calc_page, '加数1'), self.get_text(calc_page, '加数1错误消息'), self.get_text(calc_page, '加数2'), self.get_text(calc_page, '加数2错误消息'), self.get_text(calc_page, '和')]
        self.check_equal(case_info, '===点击计算后，检查加数1文本框、加数1错误信息、加数2文本框、加数2错误信息、和文本框', shiji3, yuqi3)
        self.check_all()
if __name__=='__main__':
    loader = unittest.defaultTestLoader
    suite = loader.discover('../testcase', 'ceshi_calc.py')
    report_file = open('../report/web_calc.html', 'wb')
    runner = HTMLTestRunner(report_file, title='webcalc功能测试报告', description='报告环境描述', verbosity=2)
    runner.run(suite)