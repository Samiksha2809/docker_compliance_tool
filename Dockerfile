FROM nginx

# Create non-root user
RUN useradd -m nginxuser

# Fix nginx config
RUN sed -i 's/listen       80;/listen       8080;/' /etc/nginx/conf.d/default.conf
RUN sed -i 's/user  nginx;//' /etc/nginx/nginx.conf
RUN sed -i 's|error_log .*|error_log /dev/stderr;|' /etc/nginx/nginx.conf
RUN sed -i 's|access_log .*|access_log /dev/stdout;|' /etc/nginx/nginx.conf

# Create required directories
RUN mkdir -p /var/cache/nginx/client_temp /var/run /var/log/nginx /tmp \
    && chown -R nginxuser:nginxuser /var/cache/nginx /var/run /var/log/nginx /etc/nginx /tmp

# Remove entrypoint scripts (IMPORTANT)
RUN rm -rf /docker-entrypoint.d/*

# Switch user
USER nginxuser

EXPOSE 8080

# 👇 THIS IS THE MOST IMPORTANT LINE
CMD ["nginx", "-g", "daemon off;"]
