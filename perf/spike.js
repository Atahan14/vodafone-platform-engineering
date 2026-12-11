import http from 'k6/http';
import { check } from 'k6';
import { Rate, Counter } from 'k6/metrics';

const URL = __ENV.BASE_URL ||
  'http://web-portal.prod.svc.cluster.local:8080';

const success = new Rate('business_success');
const failures = new Counter('failed_order_pages');

export const options = {
  scenarios: {
    spike: {
      executor: 'ramping-arrival-rate',
      startRate: 5,
      timeUnit: '1s',
      preAllocatedVUs: 100,
      maxVUs: 150,
      stages: [
        { duration: '30s', target: 5 },
        { duration: '5s', target: 30 },
        { duration: '120s', target: 30 },
        { duration: '5s', target: 5 },
        { duration: '30s', target: 5 },
      ],
    },
  },
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.01'],
    business_success: ['rate>=0.99'],
    dropped_iterations: ['count==0'],
  },
};

export default function () {
  const res = http.get(URL + '/', { redirects: 0 });
  const rows = res.html().find('table tbody tr');

  const ok = res.status === 200 &&
    rows.size() === 10 &&
    rows.first().find('td').first().text().trim() === 'ORD-1001';

  success.add(ok);
  failures.add(ok ? 0 : 1);
  check(res, { 'Order page successful': () => ok });
}
