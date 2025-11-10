from pathlib import Path

import pytest

from pytest_result_sender import plugin

pytest_plugins = "pytester"  # 我是测试开发


@pytest.fixture(autouse=True)
def mock():

    bak_data = plugin.data
    plugin.data = {
        "passed": 0,
        "failed": 0,
    }
    # 创建一个干净的测试环境
    yield

    # 恢复测试环境
    plugin.data = bak_data


@pytest.mark.parametrize("send_when", ["every", "on_fail"])
def test_send_when(send_when, pytester: pytest.Pytester, tmp_path: Path):
    config_path = tmp_path.joinpath("pytest.ini")
    # 动态创建一个临时的配置文件
    config_path.write_text(
        f"""        
[pytest]
send_when = {send_when}
send_api = https://baidu.com
"""
    )
    # 手动将自定义插件添加到pytester的插件列表（强制加载）
    pytester.plugins.append(plugin)
    # 解析配置文件
    config = pytester.parseconfig(config_path)

    # 断言自定义ini项被正确读取
    assert config.getini("send_when") == send_when

    # 创建 conftest.py 来注册插件
    pytester.makeconftest(
        """
            import sys
            from pathlib import Path
            # 将插件目录添加到路径
            plugin_dir = Path(__file__).parent.parent.parent / "src"
            if str(plugin_dir) not in sys.path:
                sys.path.insert(0, str(plugin_dir))

            # 注册插件
            pytest_plugins = ["pytest_result_sender.plugin"]
        """
    )

    pytester.makepyfile(  # 构造场景，用例全部测试通过
        """
        def test_pass():
            ...
        """
    )

    pytester.runpytest("-c", str(config_path))

    # #如何断言，插件到底有没有发送结果？
    if send_when == "every":
        assert plugin.data["send_done"] == 1
    else:
        assert plugin.data.get("send_done") is None


@pytest.mark.parametrize("send_api", ["http://baidu.com", ""])
def test_send_api(send_api, pytester: pytest.Pytester, tmp_path: Path):
    config_path = tmp_path.joinpath("pytest.ini")
    # 动态创建一个临时的配置文件
    config_path.write_text(
        f"""        
[pytest]
send_when = every
send_api = {send_api}
"""
    )
    # 手动将自定义插件添加到pytester的插件列表（强制加载）
    pytester.plugins.append(plugin)
    # 解析配置文件
    config = pytester.parseconfig(config_path)

    # 断言自定义ini项被正确读取
    assert config.getini("send_api") == send_api

    # 创建 conftest.py 来注册插件
    pytester.makeconftest(
        """
            import sys
            from pathlib import Path
            # 将插件目录添加到路径
            plugin_dir = Path(__file__).parent.parent.parent / "src"
            if str(plugin_dir) not in sys.path:
                sys.path.insert(0, str(plugin_dir))

            # 注册插件
            pytest_plugins = ["pytest_result_sender.plugin"]
        """
    )

    pytester.makepyfile(  # 构造场景，用例全部测试通过
        """
        def test_pass():
            ...
        """
    )

    pytester.runpytest("-c", str(config_path))

    # #如何断言，插件到底有没有发送结果？
    if send_api:
        assert plugin.data["send_done"] == 1
    else:
        assert plugin.data.get("send_done") is None
