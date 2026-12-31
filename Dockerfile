FROM busybox:1.37
COPY public /public
USER 10001
CMD ["sh", "-c", "exec httpd -f -p \"$PORT\" -h /public"]
