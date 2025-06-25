const axios = require('axios');
const Transport = require('winston-transport');

class LokiTransport extends Transport {
  constructor(options = {}) {
    super(options);
    this.lokiUrl = options.lokiUrl || 'http://loki:3100/loki/api/v1/push';
    this.serviceName = options.serviceName || 'webui';
  }

  log(info, callback) {
    const logEntry = {
      timestamp: new Date().toISOString(),
      level: info.level,
      message: info.message,
      service: this.serviceName,
      ...info
    };

    const payload = {
      streams: [
        {
          stream: {
            service: this.serviceName,
            level: info.level,
            job: 'direct_push'
          },
          values: [
            [String(Date.now() * 1000000), JSON.stringify(logEntry)]
          ]
        }
      ]
    };

    // Send to Loki (non-blocking)
    axios.post(this.lokiUrl, payload, { timeout: 1000 })
      .catch(() => {}); // Don't fail if Loki is unavailable

    callback();
  }
}

module.exports = LokiTransport;