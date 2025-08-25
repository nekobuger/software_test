import os
from common.log import log
project_path=os.path.dirname(os.path.dirname(__file__))

def read_casedata(xlsfile, columns=None, dtype=None):
    """
    功能：读取并处理用例
    参数：xlsfile为excel用例文件名，columns要读取的列名列表，dtype要转换数据类型的列名和类型字典
    返回值：二维用例列表[[用例信息, 页面地址, 页面字段多个列, 预期结果多个列],]
    """
    try:
        import pandas
        from common.conf import Conf
        xlsfile=project_path+'\\data\\'+xlsfile
        data=pandas.read_excel(xlsfile, usecols=columns, dtype=dtype, keep_default_na=False) #data是内存中的一张表
        data['用例编号']=data['用例编号'].astype(str)
        case_info=data['用例编号']+'-'+data['用例标题'] #case_info是内存中一列数据，不在data表中
        data.insert(0, '用例信息', case_info) #把内存中case_info一列数据插入到内存data表中的第0号列，新列名叫用例信息
        del data['用例编号'], data['用例标题'] #删除内存表data中的用例编号列、用例标题列
        cases=data.values.tolist() #values是值，不包括列名
        log().info(f'读用例文件{xlsfile}成功')
        return cases
    except BaseException as e:
        log().error(f'读用例文件{xlsfile}出错==错误类型：{type(e).__name__}==错误内容：{e}')
        exit()

if __name__=='__main__': #调试代码
    print(read_casedata('web_calc.xlsx'))
    # print(read_casedata('web_calc.xlsx', ['用例编号','用例标题','进入页面预期', '加数1', '加数2', '输入数据后页面预期', '计算后弹窗预期', '计算后页面预期', '案例性质'], dtype={'加数1':str}))