import http from 'k6/http';
import { check } from 'k6';

const BASE_URL = __ENV.BASE_URL ||
  'http://web-portal.prod.svc.cluster.local:8080';

export const options = {
  stages: [
    { duration: '30s', target: 2 },
    { duration: '30s', target: 5 },
    { duration: '30s', target: 10 },
    { duration: '30s', target: 15 },
    { duration: '30s', target: 20 },
    { duration: '30s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.01'],
    checks: ['rate>=0.99'],
  },
};

export default function () {
  const res = http.get(BASE_URL + '/');

  check(res, {
    'HTTP 200': (r) => r.status === 200,
    'orders list rendered': (r) =>
      r.body.includes('ORD-1001'),
    'summary rendered': (r) =>
      r.body.includes('Toplam'),
  });
}
