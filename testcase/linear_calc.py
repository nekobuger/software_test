from time import sleep
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.chrome.options import Options

#1、打开浏览器
opts = Options()
opts.add_experimental_option('detach', True) #不自动关闭chrome
browser=webdriver.Chrome(options=opts, service=Service('../drivers/chromedriver.exe')) #某driver.exe默认要放到python.exe所在目录中(使用系统解释器时放到python安装目录中，虚拟环境时放到Scripts中)
#2、打开网页
browser.get('http://39.106.128.125/webcalc')
browser.maximize_window()
#3、获得一条用例(正例、反例至少各来一条试验)，解包这条用例
# case=['calc_01','测试一个正整数加一个2位正小数', '空字符串;请输入-100到100之间的数，最多两位小数;空字符串;请输入-100到100之间的数，最多两位小数;空字符串', 23, 3.45, '23;空字符串;3.45;空字符串;空字符串', '', '23;空字符串;3.45;空字符串;26.45', '正例']
case=['calc_07','测试3位小数加一个数', '空字符串;请输入-100到100之间的数，最多两位小数;空字符串;请输入-100到100之间的数，最多两位小数;空字符串', 3.456, 47, '3.456;请输入-100到100之间的数，最多两位小数;47;空字符串;空字符串', '请输入-100到100之间的数，最多两位小数！', '3.456;请输入-100到100之间的数，最多两位小数;47;空字符串;空字符串', '反例']
case_id, case_title, pre_input_msg, num1, num2, after_input_msg, alert_yuqi, after_jisuan_yuqi, anli=case #用例编号、用例标题、进入页面预期、加数1、加数2、输入数据后页面预期、计算后弹窗预期、计算后页面预期、案例性质
#4、打开网页后，检查页面正确或错误的文字
yuqi1=pre_input_msg.replace('空字符串', '').split(';')
shiji1=[browser.find_element(By.ID, 'num1').get_attribute('value'), browser.find_element(By.ID, 'errMsg1').text, browser.find_element(By.ID, 'num2').get_attribute('value'), browser.find_element(By.ID, 'errMsg2').text, browser.find_element(By.ID, 'sum').get_attribute('value')]
if shiji1==yuqi1:
    print(case_id+case_title+'===打开网页后，检查加数1文本框、加数1错误信息、加数2文本框、加数2错误信息、和文本框，测试通过')
else:
    print(case_id+case_title+f'===打开网页后，检查加数1文本框、加数1错误信息、加数2文本框、加数2错误信息、和文本框，测试失败，预期结果：{yuqi1}，实际结果：{shiji1}')
#5、输入数据
browser.find_element(By.ID, 'num1').send_keys(str(num1))
browser.find_element(By.ID, 'num2').send_keys(str(num2))
sleep(1)
#6、检查页面正确或错误的文字
yuqi2=after_input_msg.replace('空字符串','').split(';')
shiji2=[browser.find_element(By.ID, 'num1').get_attribute('value'), browser.find_element(By.ID, 'errMsg1').text, browser.find_element(By.ID, 'num2').get_attribute('value'), browser.find_element(By.ID, 'errMsg2').text, browser.find_element(By.ID, 'sum').get_attribute('value')]
if shiji2==yuqi2:
    print(case_id+case_title+'===输入数据后，检查加数1文本框、加数1错误信息、加数2文本框、加数2错误信息、和文本框，测试通过')
else:
    print(case_id+case_title+f'===输入数据后，检查加数1文本框、加数1错误信息、加数2文本框、加数2错误信息、和文本框1，测试失败，预期结果：{yuqi2}，实际结果：{shiji2}')
#7、点击计算
browser.find_element(By.XPATH, '/html/body/center/table/tbody/tr[5]/td[1]/button[1]').click()
#8、检查弹窗以及弹窗文字
try: #出现了弹窗：反例、不应该弹窗却弹出
    alert=WebDriverWait(browser, 3).until(expected_conditions.alert_is_present())
    alert_shiji = alert.text
    alert.accept()
    if anli == '反例':
        if alert_shiji==alert_yuqi:
            print(case_id+case_title+'===点击计算后，检查错误弹窗内容，测试通过')
        else:
            print(case_id+case_title+f'===点击计算后，检查错误弹窗内容，测试失败，预期结果：{alert_yuqi}，实际结果：{alert_shiji}')
    else: #正例
        print(case_id + case_title + f'===点击计算后，检查错误弹窗内容，测试失败，预期结果：不应该出现弹窗，实际结果：弹窗"{alert.text}"')
except: #没出现弹窗
    if anli == '反例':
        print(case_id + case_title + f'===点击计算后，检查错误弹窗内容，测试失败，预期结果：弹窗"{alert_yuqi}"，实际结果：未弹出窗口')
finally:
#9、不论是否弹窗，都检查页面文字
    yuqi3 = after_jisuan_yuqi.replace('空字符串', '').split(';')
    shiji3= [browser.find_element(By.ID, 'num1').get_attribute('value'), browser.find_element(By.ID, 'errMsg1').text, browser.find_element(By.ID, 'num2').get_attribute('value'), browser.find_element(By.ID, 'errMsg2').text, browser.find_element(By.ID, 'sum').get_attribute('value')]
    if shiji3 == yuqi3:
        print(case_id + case_title + '===点击计算后，检查加数1文本框、加数1错误信息、加数2文本框、加数2错误信息、和文本框1，测试通过')
    else:
        print(case_id + case_title + f'===点击计算后，检查加数1文本框、加数1错误信息、加数2文本框、加数2错误信息、和文本框1，测试失败，预期结果：{yuqi3}，实际结果：{shiji3}')
#10、退出浏览器，结束测试
    browser.quit()