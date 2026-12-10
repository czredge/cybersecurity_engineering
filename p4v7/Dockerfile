# booking-mini image (LAB): pinned base, no secrets, hashed dependencies, non-root, minimal contents
FROM 127.0.0.1:5000/lab/ubuntu-python@sha256:d38ef246d55ad59a6a15396796869dcfbb6ac79183f49a51a96af5959edfb7aa
RUN useradd --system --uid 10001 --no-create-home --shell /usr/sbin/nologin app
WORKDIR /app
COPY requirements.lock ./
COPY wheels/ /tmp/wheels/
RUN pip install --no-cache-dir --break-system-packages --no-index --find-links /tmp/wheels --require-hashes -r requirements.lock \
 && rm -rf /tmp/wheels
COPY app.py config.py requirements.txt ./
USER 10001
ENV BOOKING_BIND=0.0.0.0 BOOKING_HTTPS=0 PYTHONDONTWRITEBYTECODE=1
EXPOSE 5002
HEALTHCHECK --interval=30s --timeout=3s CMD python3 -c "import urllib.request,sys; urllib.request.urlopen('http://127.0.0.1:5002/admin/reports')" 2>&1 | grep -q 403 || exit 1
CMD ["python3", "app.py"]
