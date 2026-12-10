import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = __ENV.BASE_URL ||
  'http://web-portal.prod.svc.cluster.local:8080';

export const options = {
  vus: 1,
  iterations: 5,
  thresholds: {
    http_req_duration: ['p(95)<500'],
    checks: ['rate>=0.99'],
  },
};

export default function () {
  const res = http.get(BASE_URL + '/');

  check(res, {
    'HTTP 200': (r) => r.status === 200,
    'orders list rendered': (r) =>
      r.body.includes('ORD-1001'),
    'order summary rendered': (r) =>
      r.body.includes('Toplam'),
  });

  sleep(1);
}
