from django.db import models  # noqa: F401

# Tidak ada model di sini secara sengaja.
#
# App ini bersifat stateless: file yang diupload dan hasil report
# TIDAK disimpan ke database maupun ke storage. Semua diproses
# in-memory lalu langsung dikembalikan sebagai file download ke user.
# Tidak ada history/log yang tersimpan.
