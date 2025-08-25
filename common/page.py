import os
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import win32api
from datetime import datetime
from time import sleep, strftime
from PIL import ImageGrab
from pywinauto import Application, keyboard
from selenium import webdriver
from selenium.common import NoSuchElementException
from selenium.common.exceptions import TimeoutException, JavascriptException, SessionNotCreatedException, ElementNotInteractableException, InvalidSelectorException
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.wait import WebDriverWait
from common.log import log

project_path=os.path.dirname(os.path.dirname(__file__))


def screenshot():
    """比对失败截图"""
    try:
        sleep(2)
        origin = win32api.MonitorFromPoint((0, 0))
        monitor_info = win32api.GetMonitorInfo(origin)
        area = monitor_info.get("Work")
        image = ImageGrab.grab(area)
        now = datetime.now()
        milliseconds = now.microsecond // 1000  #除以1000得到毫秒
        now_time = strftime("%Y%m%d_%H%M%S") + f'_{milliseconds:03d}'  #年月日_时分秒
        filename = f'../screenshots/{now_time}.png'.replace('\\', '/') #不能使用绝对路径
        image.save(filename) #绝对路径的图片在网页中无法显示
        return filename
    except Exception as e:
        log().error(f'截图出错：{type(e)} {e}')
        return None

def upload(file_path, filenames):
        '''
        功能：第三方上传文件
        参数：
            file_path切换目录时的文件所在路径
            filenames为要上传的文件名，一个文件的写法为'filename1'，多个文件的写法为'"filename1" "filename2"'
        '''
        try:
            sleep(2)
            app = Application().connect(title='打开') #连接窗口标题名为文件上传的程序
            win = app.window(title='打开') #切换到标题为文件上传的窗口
            fpath = win.child_window(class_name='ToolbarWindow32', found_index=2) #切换到工具栏
            fpath.click() #不能加fpath.set_focus()
            keyboard.send_keys(f'{file_path}', with_spaces=True) #输入路径，路径带空格
            keyboard.send_keys('{ENTER}') #回车
            txt = win.child_window(class_name='Edit', found_index=0)  # 切换到文本框
            sleep(1)
            txt.set_text(filenames) #输入文件名
            btn = win.child_window(class_name='Button', title="打开(&O)")
            sleep(1)
            btn.set_focus()  # 获得焦点(光标在btn上)
            btn.click()
            log().info(f'上传文件{file_path}/{filenames}完成')
        except Exception as e:
            log().error(f'上传文件{file_path}/{filenames}出错：{type(e)} {e}')
            exit()

class Page:
    """网页页面类"""
    @classmethod #后期被@classmethod的方法调用，这里必须用@classmethod
    def open_browser(cls):
        """打开浏览器"""
        try:
            userdir=r'C:\Chrome\user' #账号密码信息存储在这里
            opts=Options()
            opts.add_argument(f"user-data-dir={userdir}")
            opts.add_experimental_option('detach', True) #不自动关闭chrome
            cls.browser = webdriver.Chrome(options=opts, service=Service(
                project_path + '/drivers/chromedriver.exe')) #某driver.exe默认要放到python.exe所在目录中(使用系统解释器时放到python安装目录中，虚拟环境时放到Scripts中)
            cls.browser.maximize_window()
            log().info(f'启动Chrome浏览器')
        except SessionNotCreatedException as e:
            s=str(e)
            e=s[s.index('Message:'):s.index('Stacktrace')]
            log().error(f'启动Chrome浏览器出错：请关闭已经打开的Chrome浏览器或尝试解决下面的错误(大致的原因有未安装Chrome浏览器、未安装chromedriver或位置不对、chrome与chromedriver版本不一致)：{e}')
            exit()
        except Exception as e:
            log().error(f'启动Chrome浏览器出错：{type(e)} {e}')
            exit()

    def open_page(self, url):
        """打开网页"""
        try:
            self.browser.get(url)
            log().info(f'打开网址{url}')
        except Exception as e:
            log().error(f'打开网址{url}出错：{type(e)} {e}')

    def close_page(self):
        """关闭当前网页"""
        try:
            self.browser.close()
            log().info(f'关闭网页')
        except Exception as e:
            log().error(f'关闭网页出错：{e}')

    @classmethod
    def quit_browser(cls):
        """退出浏览器"""
        try:
            cls.browser.quit()
            log().info(f'退出浏览器')
        except Exception as e:
            log().error(f'退出浏览器出错：{e}')

    def clear(self, page_dict, field):
        """清除页面page_dict中field字段如文本框、密码框、多行文本框中的文字"""
        try:
            locator=page_dict[field] #(By.ID, 'num1')
            element=self.browser.find_element(*locator) #find_element(*(By.ID, 'num1'))
            element.clear()
            log().info(f'清空"{page_dict['__name__']}"页面中的"{field}"') #已覆盖
        except ElementNotInteractableException: #selenium可以定位但不能清空(提示不能交互)，改用js清空页面page_dict中元素field字段
            err=self.__js_input_text(element, '')
            if err==0:
                log().info(f'selenium定位的元素不能交互，改用js清空"{page_dict['__name__']}"页面中的"{field}"')
            else:
                log().error(f'selenium定位的元素不能交互，改用js清空"{page_dict['__name__']}"页面中的"{field}"出错：{type(err)} {err}')
                exit()
        except NoSuchElementException:
            if locator[0] == By.CSS_SELECTOR:
                err=self.__js_find_input_text(locator[1], '')
                if err==0:
                    log().info(f'selenium未定位到元素，改用js+css定位，清空"{page_dict['__name__']}"页面中的"{field}"')
                else:
                    log().error(f'selenium未定位到元素，改用js+css定位，清空"{page_dict['__name__']}"页面中的"{field}"出错：CSS表达式{locator}未定位到元素') #已覆盖
                    exit()
            else:
                log().error(f'selenium未定位到元素，改用js+css定位，清空"{page_dict['__name__']}"页面中的"{field}"出错：js定位不支持非CSS定位表达式{locator}') #已覆盖
                exit()
        except KeyError as e:
            log().error(f'清空"{page_dict['__name__']}"页面中的"{field}"出错：字段名{e}不存在') #已覆盖
            exit()
        except InvalidSelectorException:
            log().error(f'清空"{page_dict['__name__']}"页面中的"{field}"出错：{locator[0]}定位表达式"{locator[1]}"语法不正确')
            exit()
        except Exception as e:
            log().error(f'清空"{page_dict['__name__']}"页面中的"{field}"出错：({type(e)}){e}')
            exit()

    def input_text(self, page_dict, field, text):
        """在页面page_dict中field字段如文本框、密码框、多行文本框中输入文字text；如果因元素不能交互而不能输入，则自动改用js输入；如果因元素不存在而不能定位，则自动改用js定位，但要求使用者必须使用css定位表达式"""
        try:
            locator=page_dict[field]
            element=self.browser.find_element(*locator)
            element.send_keys(text)
            log().info(f'在"{page_dict['__name__']}"页面的"{field}"中输入"{text}"') #已覆盖
        except ElementNotInteractableException:  # selenium可以定位但不能输入文本(提示不能交互)，改用js在页面page_dict中元素field字段中输入文字text
            err=self.__js_input_text(element, text)
            if err==0:
                log().info(f'selenium定位的元素不能交互，改用js在"{page_dict['__name__']}"页面的"{field}"中输入"{text}"')
            else:
                log().error(f'selenium定位的元素不能交互，改用js在"{page_dict['__name__']}"页面的"{field}"中输入"{text}"出错：{type(err)} {err}')
                exit()
        except NoSuchElementException: #元素不能定位时，自动转js作为，但必须提供css定位表达式
            if locator[0] == By.CSS_SELECTOR:
                err=self.__js_find_input_text(locator[1], text)
                if err==0:
                    log().info(f'selenium未定位到元素，改用js+css定位，在"{page_dict['__name__']}"页面的"{field}"中输入"{text}"')
                else:
                    log().error(f'selenium未定位到元素，改用js+css定位，在"{page_dict['__name__']}"页面的"{field}"中输入"{text}"出错：CSS表达式{locator}未定位到元素') #已覆盖
                    exit()
            else:
                log().error(f'selenium未定位到元素，改用js+css定位，在"{page_dict['__name__']}"页面的"{field}"中输入"{text}"出错：js定位不支持非CSS定位表达式{locator}') #已覆盖
                exit()
        except KeyError as e:
            log().error(f'在"{page_dict['__name__']}"页面的"{field}"中输入"{text}"出错：字段名{e}不存在') #已覆盖
            exit()
        except InvalidSelectorException:
            log().error(f'在"{page_dict['__name__']}"页面的"{field}"中输入"{text}"出错：{locator[0]}定位表达式"{locator[1]}"语法不正确')
            exit()
        except Exception as e:
            log().error(f'在"{page_dict['__name__']}"页面的"{field}"中输入"{text}"出错：({type(e)}){e}')
            exit()

    def __js_input_text(self, element, text):
        """使用js在元素element中输入文字text，适用于selenium可以定位但不能输入文本(提示不能交互)的情况"""
        try:
            if element.tag_name.lower() in ['input', 'select', 'textarea']:
                attribute = 'value'
            else:
                attribute = 'textContent'
            self.browser.execute_script(f"arguments[0].{attribute}='arguments[1]'", element, text)
            return 0
        except JavascriptException as e:
            return e

    def __js_find_input_text(self, css_selector, text):
        """使用js定位并在页面page_dict中元素field字段中输入文字text，适用于selenium无法定位的情况，只能使用CSS表达式"""
        try:
            js_cmd=f'''
                var element=document.querySelector('{css_selector}');
                var tagName=element.tagName.toLowerCase();
                if (tagName==='input' || tagName==='select' || tagName==='textarea')
                    element.value='{text}';
                else
                    element.textContent='{text}';
            '''
            self.browser.execute_script(js_cmd)
            return 0
        except JavascriptException as e:
            return e

    def click(self, page_dict, field, check_values=None, text=None):
        """单击单选按钮、命令按钮、链接、复选框(只能通过value定位和整数1开始的第几个定位即相同属性定位到的多个复选项可通过谓词索引定位1开始的第几个，不能用双标记的text定位)、下拉列表(可以通过value、text、整数1开始的第几个即相同属性定位到的一个或多个下拉列表项可通过谓词索引定位1开始的第几个，不支持index定位)、包含某些文本text的元素"""
        try:
            if '→' in field: #嵌套字典，传来的键名如'性别→女'，表示点击性别下的女，不是先点性别再点女
                keys=field.split('→')
                locator = page_dict[keys[0]][keys[1]] #element_page['性别']['女']
            else:
                locator=page_dict[field]
            if not check_values: #非复选框
                if text and '%s' in text:
                    element=self.browser.find_element(locator[0], locator[1]%text)
                    element.click()
                    log().info(f'点击"{page_dict['__name__']}"页面中"{field}"下的文本"{text}"')
                else:
                    element=self.browser.find_element(*locator)
                    element.click()
                    log().info(f'点击"{page_dict['__name__']}"页面中的"{field}"')
            else: #复选框
                for i in check_values:
                    self.browser.find_element(locator[0], locator[1]%i).click()
                log().info(f'点击"{page_dict['__name__']}"页面中"{field}"下的选项{check_values}') #已覆盖
        except ElementNotInteractableException: #selenium可以定位但不能输入文本(提示不能交互)，改用js点击页面page_dict中元素field字段
            err = self.__js_click(element)
            if err == 0:
                log().info(f'selenium定位的元素不能交互，改用js点击"{page_dict['__name__']}"页面中的"{field}"')
            else:
                log().error(f'selenium定位的元素不能交互，改用js点击"{page_dict['__name__']}"页面中的"{field}"出错：({type(err)}){err}')
                exit()
        except NoSuchElementException as e:
            if check_values:
                import re
                locator=(re.findall('Unable to locate element: {"method":"(.*?)"', str(e))[0], re.findall('selector":"(.*?)"}', str(e))[0])
                log().error(f'点击"{page_dict['__name__']}"页面中的"{field}"出错：未定位到元素{locator}') #已覆盖
                exit()
            if locator[0] == By.CSS_SELECTOR:
                err=self.__js_find_click(locator[1])
                if err == 0:
                    log().info(f'selenium未定位到元素，改用js+css定位，点击"{page_dict['__name__']}"页面中的"{field}"')
                else:
                    log().error(f'selenium未定位到元素，改用js+css定位，点击"{page_dict['__name__']}"页面中的"{field}"出错：CSS表达式{locator}未定位到元素') #已覆盖
                    exit()
            else:
                log().error(f'selenium未定位到元素，改用js+css定位，点击"{page_dict['__name__']}"页面中的"{field}"出错：js定位不支持非CSS定位表达式{locator}') #已覆盖
                exit()
        except KeyError as e:
            log().error(f'点击"{page_dict['__name__']}"页面中的"{field}"出错：字段名{e}不存在') #已覆盖
            exit()
        except InvalidSelectorException:
            log().error(f'点击"{page_dict['__name__']}"页面中的"{field}"出错：{locator[0]}定位表达式"{locator[1]}"语法不正确') #已覆盖
            exit()
        except Exception as e:
            log().error(f'点击"{page_dict['__name__']}"页面中的"{field}"出错：{type(e)} {e}')
            exit()

    def mouse_click(self, page_dict, fields):
        """模拟鼠标点击，适用于selenium可以定位但不能输入文本(提示不能交互)的情况，如果有多步鼠标移动后再点击，使用→作为每步的连接符"""
        try:
            flds=fields.split('→') #鼠标移动到登录上，然后点击立即登录，登录→立即登录
            for field in flds:
                locator=page_dict[field]
                e=self.browser.find_element(*locator)
                ActionChains(self.browser).move_to_element(e).click().perform()
                sleep(1)
            log().info(f'模拟鼠标点击"{page_dict['__name__']}"页面中的"{fields}"')
        except NoSuchElementException:
            log().error(f'模拟鼠标点击"{page_dict['__name__']}"页面中的"{fields}"出错：未定位到元素{locator}')
            exit()
        except InvalidSelectorException:
            log().error(f'模拟鼠标点击"{page_dict['__name__']}"页面中的"{fields}"出错：{locator[0]}定位表达式"{locator[1]}"语法不正确')
            exit()
        except KeyError as e:
            log().error(f'模拟鼠标点击"{page_dict['__name__']}"页面中的"{fields}"出错：字段名{e}不存在')
            exit()
        except Exception as e:
            log().error(f'模拟鼠标点击"{page_dict['__name__']}"页面中的"{fields}"出错：{type(e)} {e}')
            exit()

    def __js_click(self, element):
        """使用js点击，适用于selenium可以定位但不能输入文本(提示不能交互)的情况"""
        try:
            self.browser.execute_script("arguments[0].click()", element)
            return 0
        except JavascriptException as e:
            return e

    def __js_find_click(self, css_selector):
        """使用js定位元素并点击，适用于selenium无法定位的情况，只能使用CSS表达式"""
        try:
            self.browser.execute_script(f"document.querySelector('{css_selector}').click()")
            return 0
        except JavascriptException as e:
            return e

    def select(self, page_dict, field, index=None, text=None, value=None):
        """选择下拉列表、列表框中的项"""
        try:
            locator=page_dict[field]
            select_object=Select(self.browser.find_element(*locator))
            if index:
                select_object.select_by_index(index)
                sel_item=index
            elif text:
                select_object.select_by_visible_text(text)
                sel_item=text
            elif value:
                select_object.select_by_value(value)
                sel_item=value
            else:
                sel_item=None
            if sel_item:
                log().info(f'选择"{page_dict['__name__']}"页面中"{field}"下的项{sel_item}')
            else:
                log().error('请使用下标、可视文本、值选择元素')
        except NoSuchElementException:
            log().error(f'选择"{page_dict['__name__']}"页面中"{field}"下的项{sel_item}出错：未定位到元素{locator}')
            exit()
        except KeyError as e:
            log().error(f'选择"{page_dict['__name__']}"页面中"{field}"下的项{sel_item}出错：字段名{e}不存在')
            exit()
        except Exception as e:
            log().error(f'选择"{page_dict['__name__']}"页面中"{field}"下的项{sel_item}出错：{type(e)} {e}')
            exit()

    def get_attribute(self, page_dict, field, attribute):
        """获得属性值"""
        try:
            locator=page_dict[field]
            attr=self.browser.find_element(*locator).get_attribute(attribute)
            log().info(f'获取到"{page_dict['__name__']}"页面中"{field}"的属性{attribute}={attr}')
            return attr
        except NoSuchElementException:
            log().error(f'获取"{page_dict['__name__']}"页面中"{field}"的属性{attribute}出错：未定位到元素{locator}')
            exit()
        except KeyError as e:
            log().error(f'获取"{page_dict['__name__']}"页面中"{field}"的属性{attribute}出错：字段名{e}不存在')
            exit()
        except Exception as e:
            log().error(f'获取"{page_dict['__name__']}"页面中"{field}"的属性{attribute}出错：{type(e)} {e}')
            exit()

    def get_text(self, page_dict, field):
        """5s内获得文本(可以获得单标记value值、双标记text值和浮动文本，但不能获得模式弹窗文本<用户必须先处理弹窗如点击按钮或输入内容后才能继续操作页面其他部分，如alert、confirm、prompt>)"""
        try:
            locator=page_dict[field]
            element = self.wait_element(locator)
            if element: #selenium定位到元素
                if element.tag_name.lower() in ['input', 'select', 'textarea']:
                    text = element.get_attribute('value')
                else:
                    text = element.text
                if text == '':
                    log_text = '空字符串'
                elif text:
                    log_text = f"'{text}'"
                else:
                    log_text = text
                log().info(f'获取到"{page_dict['__name__']}"页面中"{field}"的文本为{log_text}') #已覆盖
                return text
            else:
                if locator[0] == By.CSS_SELECTOR:
                    text=self.__js_find_get_text(locator[1])
                    if type(text)==JavascriptException:
                        log().error(f'selenium未定位到元素，改用js+css定位，获取"{page_dict['__name__']}"页面中"{field}"的文本出错：CSS表达式{locator}未定位到元素') #已覆盖
                        exit()
                    if text=='':
                        log_text='空字符串'
                    elif text:
                        log_text=f"'{text}'"
                    else:
                        log_text=text
                    log().info(f'selenium未定位到元素，改用js+css定位，获取到"{page_dict['__name__']}"页面中"{field}"的文本为{log_text}')
                    return text
                else:
                    log().error(f'使用js获取"{page_dict['__name__']}"页面中"{field}"的文本出错：js定位不支持非CSS定位表达式{locator}')
                    exit()
        except KeyError as e:
            log().error(f'获取"{page_dict['__name__']}"页面中"{field}"的文本出错：字段名{e}不存在')
            exit()
        except Exception as e:
            log().error(f'获取"{page_dict['__name__']}"页面中"{field}"的文本出错：{type(e)} {e}')
            exit()

    def __js_find_get_text(self, css_selector):
        """js定位并获得文本(可以获得单标记value值、双标记text值和浮动文本，但不能获得模式弹窗文本<用户必须先处理弹窗如点击按钮或输入内容后才能继续操作页面其他部分，如alert、confirm、prompt>)，适用于selenium无法定位的情况"""
        try:
            js_cmd = f'''
                var element=document.querySelector('{css_selector}');
                var tagName=element.tagName.toLowerCase();
                if (tagName==='input' || tagName==='select' || tagName==='textarea')
                    return element.value;
                else
                    return element.textContent;
            '''
            text=self.browser.execute_script(js_cmd)
            return text
        except JavascriptException as e:
            return e

    def wait_element(self, locator=None, condition='presence', timeout=5, poll_frequency=0.5):
        """
        功能：5s内显式等待元素出现
        返回值：定位到元素时返回元素，未定位元素时返回None
        """
        try:
            if condition == 'presence':
                return WebDriverWait(self.browser, timeout, poll_frequency).until(expected_conditions.presence_of_element_located(locator))
            elif condition == 'alert':
                return WebDriverWait(self.browser, timeout, poll_frequency).until(expected_conditions.alert_is_present())
            else:
                log().error(f'自行补充显式等待定位代码')
                return None
        except TimeoutException: #未定位到元素
            return None

    def get_title(self):
        """获得网页标题"""
        try:
            title=self.browser.title
            log().info(f'浏览器标题为{self.browser.title}')
            return title
        except Exception as e:
            log().error(f'获取浏览器标题出错：{type(e)} {e}')
            exit()

    def switch_frame(self, index_id_name=None, locator=None):
        """切换框架"""
        try:
            if index_id_name:
                self.browser.switch_to.frame(index_id_name)
                log().info(f'在{self.browser.title}页面中切换框架到{index_id_name}')
            elif locator:
                self.browser.switch_to.frame(self.browser.find_element(*locator))
                log().info(f'在{self.browser.title}页面中使用{locator}切换框架')
            else:
                log().error('只能通过框架编号、id、name或者其他定位方式切换框架')
                exit()
        except Exception as e:
            log().error(f'在{self.browser.title}页面中使用{locator}切换框架出错：{e}')
            exit()

    def switch_window(self, title=None, index=-1):
        """切换窗口"""
        try:
            windows=self.browser.window_handles
            if title:
                for win in windows:
                    self.browser.switch_to.window(win)
                    page_title=self.browser.title
                    if title in page_title:
                        log().info(f'切换窗口到{title}')
                        return
            elif index:
                self.browser.switch_to.window(windows[index])
                which=f'第{index+1}' if index >-1 else f'倒数第{-index}'
                log().info(f'切换到{which}个窗口')
            else:
                log().error('请自己想办法切换窗口')
                exit()
        except Exception as e:
            log().error(f'切换窗口到{title}出错：{e}')
            exit()

    def scroll_to_top(self):
        """滚动整个窗口到屏幕顶端"""
        self.browser.execute_script("document.documentElement.scrollTop=0")
        log().info(f'滚动页面到屏幕顶部')

    def scroll_to_bottom(self):
        """滚动整个窗口到屏幕底部"""
        self.browser.execute_script("window.scrollTo(0,document.body.scrollHeight)")
        log().info(f'滚动页面到屏幕底部')

    def scroll_to_element(self, page_dict, field):
        """滚动窗口到元素处"""
        locator = page_dict[field]
        element = self.wait_element(*locator)
        self.browser.execute_script("arguments[0].scrollIntoView()", element)
        log().info(f'滚动页面到页面{page_dict}中字段{field}处')

if __name__=='__main__':
    from locators.page_element import element_page
    p = Page()
    p.open_browser()
    p.open_page('file:///D:/二阶段/selenium部分/selenium资料/selenium-html案例/element.html')
    sleep(3)
    # ------------------------------------------------------------------------------------
    # p.scroll_to_bottom()
    # ------------------------------------------------------------------------------------
    p.clear(element_page, '姓名') #√
    # p.clear(element_page, '姓名2') #√
    # selenium定位到了但不能交互，js操作成功
    # selenium定位到了但不能交互，js操作出错
    # selenium定位不到，js定位并操作成功
    # p.clear(element_page, '姓名5')  # selenium定位不到，js定位出错：定位表达式语法错误
    # p.clear(element_page, '姓名3') #selenium定位不到，js定位出错：定位表达式语法正确但非css表达式
    # p.clear(element_page, '姓名4') #selenium定位不到，js定位出错：css表达式语法正确但定位不到
    # p.clear(element_page, '姓') #字段名错
    # ------------------------------------------------------------------------------------
    # p.input_text(element_page, '姓名', '张三') #√
    # p.input_text(element_page, '自我介绍', '大家好') #√
    # p.input_text(element_page, '姓名5', '周三')  # selenium定位不到，js定位出错：定位表达式语法错误
    # p.input_text(element_page, '姓名3', '张三') #selenium定位不到，js定位出错：定位表达式语法正确但非css表达式
    # p.input_text(element_page, '姓名4', '张三') #selenium定位不到，js定位出错：css表达式语法正确但定位不到
    # p.input_text(element_page, '姓', '张三') #字段名错
    # ------------------------------------------------------------------------------------
    # p.input_text(element_page, '姓名', '张三')
    # sleep(3)
    # p.click(element_page, '重置') #√
    # p.click(element_page, '重置2') #selenium定位不到，js定位出错：定位表达式语法错误
    # p.click(element_page, '重置4')#selenium定位不到，js定位出错：定位表达式语法正确但非css表达式
    # p.click(element_page, '重置3') #selenium定位不到，js定位出错：css表达式语法正确但定位不到
    # p.click(element_page, '重') #字段名错
    # p.click(element_page, '个人爱好', ['computer', 'chess', 'food']) #√
    # p.click(element_page, '个人爱好', ['computer', 'che', 'food']) #selenium定位不到，定位不到che，暂不用js定位
    # p.click(element_page, '个人爱好2', ['影视娱乐', '读书读报', '绘画书法']) #定位不到影视娱乐：text指的是双标记的text，复选框不是双标记
    # p.click(element_page, '个人', ['computer', 'chess', 'food']) #字段名错
    # p.click(element_page, '请选择爱好', [1,3,4]) #注意第1个一开始选中，点击后取消选中了，第几个不能加引号
    # p.click(element_page, '请选择爱好', [1, 5, 4]) #定位不到5
    # p.click(element_page, '职业', ['艺术']) #value=√
    # p.click(element_page, '职业2', ['法律相关']) #text=√
    # p.click(element_page, '职业3', ['法律']) #text部分√
    # p.click(element_page, '职业4', [3]) #第3个，第几个不能加引号√
    # p.click(element_page, '职业5', ['影视娱乐', '读书读报', '绘画书法'])  # 定位表达式语法错
    # p.click(element_page, '掌握的技术', ['数控', '写作', '修车']) #列表框多选√
    # ------------------------------------------------------------------------------------
    # p.mouse_click(element_page, '重置') #√
    # p.mouse_click(element_page, '重置3') #定位不到
    # p.mouse_click(element_page, '重') #字段名错
    # ------------------------------------------------------------------------------------
    # p.get_text(element_page, '姓名') #√
    # p.get_text(element_page, '自我介绍') #√
    # p.input_text(element_page, '自我介绍', '大家好吗')
    # p.get_text(element_page, '自我介绍') #√
    # p.get_text(element_page, '自我介绍3') #定位不到
    # p.get_text(element_page, '自我') #字段名错
    # ------------------------------------------------------------------------------------
    # print(p.get_attribute(element_page, '姓名', 'value')) #√
    # print(p.get_attribute(element_page, '姓名', 'placeholder'))
    # print(p.get_attribute(element_page, '姓名', 'visible'))
    # ------------------------------------------------------------------------------------
    # p.open_page('file:///E:/1Software Testing/07Function/Selenium/案例/floatext.html')
    # p.click(element_page, '浮动文本按钮')
    # print(p.get_text(element_page, '浮动文本'))
    # ------------------------------------------------------------------------------------
    # p.open_page('https://tieba.baidu.com/home/creative/publish')
    # p.click(element_page, '百度上传视频')
    # sleep(2)
    # # p.upload(r'E:\1Software Testing', '日志.txt')
    # p.upload(r'E:\1Software Testing', '"日志.txt" "知识框架.txt"')  # 上传多个文件
    # # sleep(2)
    # screenshot()
    # ------------------------------------------------------------------------------------
    # xhs={'__name__':'小红书', '点':(By.XPATH, '//*[@id="exploreFeeds"]/section[1]/div/a[2]'), '评论':(By.XPATH, '//*[@id="noteContainer"]/div[4]/div[3]/div/div/div[1]/div[1]/div/div/span')}
    # p.open_page('https://www.xiaohongshu.com/explore')
    # sleep(2)
    # p.click(xhs, '点')
    # sleep(3)
    # p.get_text(xhs, '评论')