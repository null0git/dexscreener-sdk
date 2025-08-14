from dexscreener.client_sync import DexScreenerAPI
def test_init():
    api = DexScreenerAPI()
    assert api.timeout > 0
