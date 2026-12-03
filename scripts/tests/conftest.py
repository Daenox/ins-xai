def pytest_configure(config):
    config.addinivalue_line("markers", "network: needs internet access (deselect with -m 'not network')")
