FROM node:24-bookworm-slim
# A new named volume takes over owner and mode of this folder. Group 20000 is the shared group of all commands. No sticky bit: with it, Linux refuses to append to files of others
RUN install -d -g 20000 -m 2775 /evidence
COPY app /app
CMD ["node", "/app/engine.mjs"]
