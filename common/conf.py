import os
from common.log import log

project_path=os.path.dirname(os.path.dirname(__file__))
class Conf: #配置类
    def __init__(self): #initiate
        """读配置文件到成员变量中"""
        try:
            import yaml
            confilename = project_path+'/conf/server.yml'
            with open(confilename, encoding='utf-8') as confile:
                self.__conf=yaml.load(confile, Loader=yaml.FullLoader)
            log().info(f'读服务器配置文件{confilename}成功：{self.__conf}')
        except Exception as e:
            log().error(f'读服务器配置文件{confilename}出错：{e}')
            exit()

    def get_baseurl(self):
        """
        功能：获得基础网址类似于网站主页
        返回值：基础网址字符串
        """
        try:
            item='web_server'
            server_info=self.__conf[item]
            base_url='%(protocol)s://%(host)s:%(port)s%(app)s'%server_info
            log().info(f'获取基础网址成功：{base_url}')
            return base_url
        except BaseException as e:
            log().error(f'获取基础网址出错：{e}')
            exit()

if __name__=='__main__':
    a=Conf()
    print(a.get_baseurl())