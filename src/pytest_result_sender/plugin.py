from datetime import datetime, timedelta

import pytest
import requests

data = {
    "failed": 0,
    "passed": 0,
}


def pytest_addoption(parser):
    parser.addini(
        "send_when",
        help="什么时候发送测试结果，every表示每次都发送或者on_fail表示只有失败时才发送",
    )
    parser.addini("send_api", help="结果发往何处")


def pytest_runtest_logreport(report: pytest.TestReport):
    if report.when == "call":
        print("本次用例的执行结果为：", report.outcome)
        data[report.outcome] += 1


def pytest_collection_finish(session: pytest.Session):
    # 用例加载完成之后执行，包含了全部的用例
    data["total"] = len(session.items)
    print("用例的总数：", data["total"])


def pytest_configure(config: pytest.Config):
    # 配置加载完成之后执行，所有测试用例执行前执行

    data["start_time"] = datetime.now()
    data["send_when"] = config.getini("send_when")
    data["send_api"] = config.getini("send_api")

    # print(f"{datetime.now()} pytest开始执行")


def pytest_unconfigure():
    # 配置卸载完成之后，所有测试用例执行后执行

    data["end_time"] = datetime.now()

    # print(f"{datetime.now()} pytest结束执行")

    data["duration"] = datetime.now() - data["start_time"]
    data["pass_ratio"] = data["passed"] / data["total"] * 100
    data["pass_ratio"] = f"{data['pass_ratio']:.2f}%"

    # assert timedelta(seconds=3) >data['duration']>=timedelta(seconds=2)
    # assert data['total']==3
    # assert data['failed']==1
    # assert data['passed']==2
    # # print(data['pass_ratio'])
    # assert data['pass_ratio']=='66.67%'

    send_result()


def send_result():

    # 如果配置失败才发送，但实际没有失败，则不发送
    if data["send_when"] == "on_fail" and data["failed"] == 0:
        return
    # 如果没有配置API地址，则不发送
    if not data["send_api"]:
        return

    url = data["send_api"]  # 接口地址

    content = f"""
    pytest自动化测试结果

    测试时间：{data['start_time']} 
    用例数量：{data['total']} 
    执行时长：{data['duration']} 
    测试通过：<front color='green'>{data['passed']}</front> 
    测试失败：<front color='red'>{data['failed']}</front> 
    测试通过率：{data['pass_ratio']} 
    测试报告地址：http://xxxxxx 
    """
    try:
        requests.post(
            url, json={"msgtype": "markdown", "markdown": {"content": content}}
        )
    except Exception:
        pass

    data["send_done"] = 1  #
