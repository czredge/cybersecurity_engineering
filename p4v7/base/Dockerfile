# Lab base image: Ubuntu 24.04 minimal + Python, with all current security updates.
FROM lab/ubuntu-python:24.04-unpatched
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get upgrade -y -qq >/dev/null && rm -rf /var/lib/apt/lists/*
