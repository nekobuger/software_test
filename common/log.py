import logging, logging.config, os
project_path=os.path.dirname(os.path.dirname(__file__))
logging.config.fileConfig(project_path + '/logconf.ini', encoding='utf-8') #此行不能放进log函数中

def log():
    return logging.getLogger()
if __name__=='__main__': #调试代码
    log().debug('debug消息')
    log().info('info消息')
    log().warning('warning消息')
    log().error('error消息')
    log().critical('致命错误')