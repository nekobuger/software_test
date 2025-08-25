import unittest
from time import sleep
from common.conf import Conf
from common.log import log
from common.page import Page, screenshot

class BaseTestCase(unittest.TestCase, Page):
    """自动化测试用例基类，这里主要存放断言、测试固件"""
    @classmethod
    def setUpClass(cls):
        """所有用例前自动执行"""
        cls.open_browser()
        cls.url=Conf().get_baseurl()

    def setUp(self):
        """每条用例前自动执行"""
        self.open_page(self.url)
        self.__failures = []  # 存放每条用例的断言失败消息

    @classmethod
    def tearDownClass(cls):
        """所有用例后自动执行"""
        cls.quit_browser()

    def check_in(self, case_info, which_page, actual, expect):
        """
        功能：检查实际结果是否包含预期，使用in断言
        参数：case_info用例信息，which_page检查哪个网页，actual网页实际结果，expect网页预期结果
        """
        from time import sleep
        sleep(1)
        if not expect and not actual:  # '' in 'a'结果是True
            passed = True
        elif expect and not actual or not expect and actual:
            passed = False
        elif expect in actual:
            passed = True
        else:
            passed = False
        if passed:
            msg = f'{case_info}==={which_page}===结果比对成功'
            log().info(msg)
        else:
            filename = screenshot()
            msg = f'{case_info}==={which_page}===结果比对失败\n\t>>预期：{expect}\n\t>>实际：{actual}\n\t>>截图文件已保存到{filename}'
            self.__failures.append(msg.replace('\n\t', ''))
            log().warning(msg)

    def check_equal(self, case_info, which_page, actual, expect):
        """
        功能：检查实际结果是否等于预期，使用==断言
        参数：case_info用例信息，which_page检查哪个网页，actual实际结果，expect预期结果
        """
        sleep(1)
        if expect == actual:
            passed = True
        else:
            passed = False
        if passed:
            msg = f'{case_info}==={which_page}===结果比对成功'
            log().info(msg)
        else:
            filename = screenshot()
            msg = f'{case_info}==={which_page}===结果比对失败\n\t>>预期：{expect}\n\t>>实际：{actual}\n\t>>截图文件已保存到{filename}'
            self.__failures.append(msg.replace('\n\t', ''))
            log().warning(msg)

    def check_alert(self, case_info, which_alert, alert_expect=None):
        '''
        功能：弹窗断言
        参数：case_info用例信息，which_alert检查哪个弹窗，alert_expect弹窗预期文字
        '''
        alert=self.wait_element(condition='alert')
        if alert: # 出现了弹窗
            alert_actual = alert.text #获得弹窗文本
            sleep(1)
            if alert_expect:  # alert_expect不空，检查弹窗文本
                if alert_actual == alert_expect:
                    alert.accept()
                    msg = f'{case_info}==={which_alert}结果比对成功'
                    log().info(msg)
                else:
                    filename = screenshot()
                    alert.accept()
                    msg = f'{case_info}==={which_alert}结果比对失败\n\t>>预期：弹窗提示“{alert_expect}”\n\t>>实际：弹窗提示“{alert_actual}”\n\t>>截图文件已保存到{filename}'
                    self.__failures.append(msg.replace('\n\t', ''))
                    log().warning(msg)
            else:  # alert_expect为空，不应弹窗
                filename = screenshot()
                alert.accept()
                msg = f'{case_info}==={which_alert}结果比对失败\n\t>>预期：不应该出现弹窗\n\t>>实际：弹窗提示“{alert_actual}”\n\t>>截图文件已保存到{filename}'
                self.__failures.append(msg.replace('\n\t', ''))
                log().warning(msg)
        else:  # 没出现弹窗
            if alert_expect:  # alert_expect不空，预期有弹窗
                self.check_equal(case_info, which_alert, '未弹出弹窗', '弹窗提示“' + alert_expect + '”')

    def check_all(self):
        """
        功能：断言失败时，抛出断言失败异常
        """
        if self.__failures:
            raise AssertionError(str("".join(self.__failures)).replace('\n\t', ''))

# class Ceshi(BaseTestCase): #这是一个试验代码有无错误的类，试验结束务必注释掉，这里无法使用if __name__ == '__main__'进行试验
#     def testCeshi(self):
#         self.check_equal('=试验', 'equal', 2, 2)
#         self.check_in('in试验', 'in', 'hello zhsan', 'hello')
#         self.check_alert('alert试验', 'alert', '瞎写')
#         self.check_all()