### 输入命令安装相关包
* 在cmd下执行命令(此命令仅需在计算机中输入一次，自动适用于所有项目)
  * pip install pyyaml pandas openpyxl pillow pywin32 pywinauto selenium ddt -i https://pypi.doubanio.com/simple
### 线性代码testcase/linear_calc.py：
* 三个目的：拿到元素的定位方式、拿到业务流程、方便发现和解决错误
* 真正测试时不使用这个代码，甚至都可以不写这个代码，线性代码不属于框架的一部分
### 框架
* 框架是由包、模块、类和方法、函数构成的一个整体，是可以复用的代码体，供一个团队共同使用，可以用于所有软件的测试，使用者可以根据实际需要增删改代码。框架中的包名、模块名、类名、方法名、函数名等都由团队约定好，除非必需，以后不能再修改
* 1、数据文件
  * (1) 服务器信息存入conf/server.yml：测试时需要改此文件中键的值
    * conf中只存放配置文件，其他无关内容不要放到这里
    * server.yml文件中的键名由团队约定好，以后只能修改值，不能修改键名
  * (2) 用例数据存入data/*.xlsx：测试时需要上传相关文件
    * data中只存放用例数据文件，其他无关内容不要放到这里
    * excel文件中的列名由团队约定好，不能随便改
    * 一般一个功能或一个网页对应一个excel用例数据文件
  * (3) drivers/*driver.exe：存放测试时需要的各种驱动器
  * (4) 元素定位locators/*.py：修改或增加定位方式
    * locators中只存放写有定位方式代码的文件，其他无关内容不要放到这里
    * 一般一个网页中所有元素的定位方式对应一个py文件中的一个字典，py文件名由测试人员自己定义，存储定位的方式是使用字典还是其他方式可以由团队约定
  * (5) log目录：用于存放程序自动生成的日志文件，不要删除log目录，不要主动往这个目录中放其他任何内容
  * (6) report目录：用于存放程序自动生成的测试报告文件，不要删除report目录，不要主动往这个目录中放其他任何内容
  * (7) screenshots目录：用于存放程序自动生成的截图文件，不要删除screenshots目录，不要主动往这个目录中放其他任何内容
  * (8) logconf.ini：日志配置文件，只能修改第9行的日志级别和第45行的日志文件名，其他内容不要修改
* 2、公用代码common包
  * (1) 日志处理log.py
    * log()：用于在每个函数和每个类的方法中打印日志到控制台以及日志文件
  * (2) 配置类conf.py
    * Conf：配置类
      * \_\_init\_\_()：用于将配置文件内容读到内存中的成员变量中
      * get_baseurl()：用于获得基准地址或网址字符串并返回
  * (3) 读取并处理用例数据函数casedata.py
    * read_casedata(xlsfile, columns=None, dtype=None)：用于读用例数据文件xlsfile中columns指定的多列数据，可以指定某些列的数据类型dtype
  * (4) 网页操作page.py：测试时根据需要修改此文件，原有代码不能删除，可以注释
    * screenshot()：比对失败即发现缺陷时截图
    * Page：页面操作类
      * open_browser()：打开浏览器，目前支持谷歌和火狐，免登录需要修改profile的值
      * open_page(url)：打开url网址
      * close_page()：关闭当前网页
      * quit_browser()：退出浏览器
      * clear(page_dict, field)：清除页面page_dict中field字段如文本框、密码框、多行文本框中的文字
      * input_text(page_dict, field, text)：在页面page_dict中field字段如文本框、密码框、多行文本框中输入文字text
      * click(page_dict, field, check_values=None, text=None)：单击单选按钮、命令按钮、链接、复选框、下拉列表、包含某些文本text的元素
      * mouse_click(page_dict, field)：模拟鼠标点击，适用于多步鼠标移动后再点击
      * select(page_dict, field, index=None, text=None, value=None)：选择下拉列表、列表框中的项
      * get_attirbute(page_dict, field, attribute)：获得属性值
      * get_text(page_dict, field, condition='presence', timeout=5)：5s内获得文本(可以获得单标记value值、双标记text值和浮动文本，但不能获得弹窗文本)
      * wait_element(locator=None, condition='presence', timeout=5, poll_frequency=0.5)：5s内显式等待元素出现返回值：定位到元素时返回元素，未定位元素时返回None
      * get_title()：获得网页标题
      * switch_frame(index_id_name=None, locator=None)：切换框架
      * switch_window(title=None)：切换窗口
      * scroll_to_top()：滚动整个窗口到屏幕顶端
      * scroll_to_bottom()：滚动整个窗口到屏幕底部
      * scroll_to_element(page_dict, field)：滚动窗口到元素处
      * upload(file_path, filenames)：第三方上传文件，自动匹配火狐和谷歌
  * (5) 用例基类casebase.py
    * BaseTestCase(unittest.TestCase, Page)：自动化测试用例基类
      * setUpClass()：所有用例执行前自动执行的代码，重写unittest.TestCase的同名方法，方法名不能改变
      * setUp()：每条用例执行前自动执行的代码，重写unittest.TestCase的同名方法，方法名不能改变
      * tearDown()：每条用例执行完成后自动执行的代码，重写unittest.TestCase的同名方法，方法名不能改变
      * tearDownClass()：所有用例执行完成后自动执行的代码，重写unittest.TestCase的同名方法，方法名不能改变
      * check_in(case_info, which_page, actual, expect)：检查实际结果是否包含预期，使用in断言
      * check_equal(case_info, which_page, actual, expect)：检查实际结果是否等于预期，使用==断言
      * check_alert(case_info, which_alert, alert_expect=None)：切换弹窗并检查弹窗文字是否正确
      * check_all()：真正的断言，断言失败时抛出断言失败异常
    * (6) 生成测试报告WebHTMLTestRunner.py：可以改文件名，不能改此文件中的代码
* 3、自动化用例testcase包
  * 内部存放测试多个网页的py文件，一般一个网页编写一个py文件
  * 测试时主要新建、编写和修改这里的文件以及代码
  * \*.py：内部存放测试代码，py文件名由测试人员自定义
    * 自定义类名(BaseTestCase)：自动化测试用例类，类名由测试人员自定义
      * test_*()：自动化测试方法，方法名由测试人员自定义，但必须test开头，内部按照业务流程调用前面的方法和函数写代码
  * 通常本次想执行testcase包中的哪些py文件中的测试用例，就把要测试的py文件名中加上test单词，本次不测试的去掉test单词
* 4、运行测试runtest包
  * run.py：用于执行任意多个自动化测试用例，测试时根据需要修改此文件
  * loader.discover('../testcase', '\*test\*.py')中的test根据实际情况修改
  * report_name='../report/webcalc.html'中的webcalc根据实际情况修改
  * HTMLTestRunner(report_file, title='Webcalc功能测试报告', description='报告环境描述', verbosity=2)中的测试报告标题title和描述description根据实际情况修改
### 使用框架的你需要做什么
1. 修改logconf.ini中第45行的日志文件名
2. 修改conf/server.yml中的服务器信息
3. 上传正确版本的浏览器驱动器到drivers目录
4. 上传用例数据文件到data目录中
5. 在locators目录中新建或修改页面定位方式
6. 在testcase包中编写自动化测试用例代码，一个网页创建一个py文件
7. 在runtest包中的run.py中修改代码，批量执行多个网页的自动化测试用例