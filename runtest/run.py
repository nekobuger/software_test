import unittest
from common.WebHTMLTestRunner import HTMLTestRunner

loader=unittest.defaultTestLoader
suite=loader.discover('../testcase', '*test*.py')
report_name='../report/Tencent_netdesk.html'
report_file=open(report_name, 'wb')
runner=HTMLTestRunner(report_file, title='腾讯微云web端测试报告', description='报告环境描述', verbosity=2)
runner.run(suite)