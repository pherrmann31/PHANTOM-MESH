"""Fail release builds if the generated ESP-IDF config lacks working HTTPS and full CA bundle."""
import sys
from pathlib import Path
lines=Path(sys.argv[1]).read_text().splitlines()
cfg=dict(line.split('=',1) for line in lines if line.startswith('CONFIG_') and '=' in line)
assert cfg.get('CONFIG_ESP_HTTP_CLIENT_ENABLE_HTTPS')=='y','HTTPS transport disabled'
assert cfg.get('CONFIG_MBEDTLS_CERTIFICATE_BUNDLE')=='y','No root certificate bundle'
assert cfg.get('CONFIG_MBEDTLS_CERTIFICATE_BUNDLE_DEFAULT_FULL')=='y','Full root CA bundle missing'
assert int(cfg.get('CONFIG_MBEDTLS_CERTIFICATE_BUNDLE_MAX_CERTS','0'))>=100,'Certificate bundle limited'
assert cfg.get('CONFIG_ESP_TLS_USING_MBEDTLS')=='y','TLS missing'
assert cfg.get('CONFIG_ESP_TLS_INSECURE')!='y','Insecure TLS enabled'
print('PASS: generated ESP32-S3 SDK config: HTTPS/TLS, full CA bundle, capacity, no insecure TLS.')
