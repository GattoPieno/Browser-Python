import json
import os

class AppSettings:
    SETTINGS_FILE = os.path.join(os.path.dirname(__file__), '..', 'app_settings.json')
    DEFAULTS = {
        "language": "English",
        "theme": "Light",
        "storage_path": "C:\\Users\\Nam\\.genlogin\\profiles",
        "storage_radio": "use",
        "check_proxy": False,
        "sync_indexeddb": False,
        "chrome_args": "",
        "bookmarks": "Facebook|Facebook|https://www.facebook.com/\nFacebook|Notifications|https://www.facebook.com/settings?tab=notifications\nFacebook|Account Quality|https://www.facebook.com/accountquality\nFacebook|Ads Manager|https://www.facebook.com/adsmanager/manage/campaigns\nFacebook|Billing|https://www.facebook.com/ads/manager/account_settings/account_billing\nFacebook|Business Manager|https://business.facebook.com/select\nDropshipping|Amazon|https://www.amazon.com/\nDropshipping|eBay|https://ebay.com/\nDropshipping|Walmart|https://walmart.com/\nDropshipping|Shopify|https://shopify.com/"
    }

    _settings = DEFAULTS.copy()

    @classmethod
    def load(cls):
        try:
            with open(cls.SETTINGS_FILE, 'r', encoding='utf-8') as f:
                cls._settings = json.load(f)
        except Exception:
            cls._settings = cls.DEFAULTS.copy()

    @classmethod
    def save(cls):
        with open(cls.SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(cls._settings, f, indent=2)

    @classmethod
    def get(cls, key, default=None):
        return cls._settings.get(key, default)

    @classmethod
    def set(cls, key, value):
        cls._settings[key] = value
        cls.save()

    @classmethod
    def all(cls):
        return cls._settings.copy()

AppSettings.load()
