import http from 'k6/http';
import { Rate } from 'k6/metrics';

const success = new Rate('business_success');
const base = __ENV.BASE_URL;

export const options = {
  scenarios: {
    smoke: {
      executor: 'constant-arrival-rate',
      rate: 1,
      timeUnit: '1s',
      duration: '30s',
      preAllocatedVUs: 5,
      maxVUs: 10,
    },
  },
  thresholds: {
    http_req_duration: ['p(95)<' + (__ENV.P95_LIMIT_MS || '500')],
    http_req_failed: ['rate<0.01'],
    business_success: ['rate>=0.99'],
    dropped_iterations: ['count==0'],
  },
};

export default function () {
  if (!base) throw new Error('BASE_URL required');

  const res = http.get(base + '/', {
    timeout: '10s',
  });

  let valid = false;

  if (res.status === 200 && res.body) {
    const doc = res.html();
    valid =
      doc.find('table tbody tr').size() === 10 &&
      doc.find('table tbody tr td').first().text().trim()
        === 'ORD-1001';
  }

  success.add(valid);
}
