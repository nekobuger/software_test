from selenium.webdriver.common.by import By
calc_page={
    '__name__': 'calc_page', #自定义元数据(用于解释描述数据等)如网页名字
    '加数1': (By.ID, 'num1'),
    '加数2': (By.ID, 'num2'),
    '和': (By.ID, 'sum'),
    '加数1错误消息': (By.ID, 'errMsg1'),
    '加数2错误消息': (By.ID, 'errMsg2'),
    '计算': (By.XPATH, '/html/body/center/table/tbody/tr[5]/td[1]/button[1]'),
    '重置': (By.CSS_SELECTOR, 'body > center:nth-child(1) > table:nth-child(1) > tbody:nth-child(1) > tr:nth-child(5) > td:nth-child(1) > button:nth-child(2)')
}