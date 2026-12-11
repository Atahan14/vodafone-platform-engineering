import http from 'k6/http';
import { check } from 'k6';
import { Rate, Counter } from 'k6/metrics';

const URL = __ENV.BASE_URL ||
  'http://web-portal.prod.svc.cluster.local:8080';

const success = new Rate('business_success');
const failures = new Counter('failed_order_pages');

export const options = {
  scenarios: {
    constant_load: {
      executor: 'constant-arrival-rate',
      rate: Number(__ENV.RPS || 5),
      timeUnit: '1s',
      duration: __ENV.DURATION || '2m',
      preAllocatedVUs: 60,
      maxVUs: 100,
    },
  },
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.01'],
    business_success: ['rate>=0.99'],
    failed_order_pages: ['count==0'],
    dropped_iterations: ['count==0'],
  },
};

export default function () {
  const res = http.get(URL + '/', { redirects: 0 });
  let ok = false;

  if (res.status === 200 && res.body) {
    try {
      const rows = res.html().find('table tbody tr');
      ok = rows.size() === 10 &&
        rows.first().find('td').first().text().trim() === 'ORD-1001';
    } catch (_) {
      ok = false;
    }
  }

  success.add(ok);
  failures.add(ok ? 0 : 1);
  check(res, { 'Order page successful': () => ok });
}
