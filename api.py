import requests

url = "http://xxxxx"  # 接口地址

content = """
pytest自动化测试结果

测试时间：xxx-xxx-xx <br/>
用例数量：100 <br/>
执行时长：50 <br/>
测试通过：<front color='green'>2</front> <br/>
测试失败：<front color='red'>1</front> <br/>
测试通过率：66.67% <br/>
测试报告地址：http://xxxxxx <br/>
"""

requests.post(url, json={"msgtype": "markdown", "markdown": {"content": content}})
