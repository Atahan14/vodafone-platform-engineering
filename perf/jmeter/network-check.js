import http from 'k6/http';
import { check } from 'k6';

export const options = {
  vus: 1,
  iterations: 1,
  thresholds: { checks: ['rate==1'] },
};

export default function () {
  const targets = [
    ['web-portal.prod.svc.cluster.local:8080', true],
    ['orders-api.prod.svc.cluster.local:8080', false],
    ['1.1.1.1:80', false],
  ];

  for (const [target, allowed] of targets) {
    const r = http.get('http://' + target, {
      timeout: '5s',
      redirects: 0,
    });
    console.log(target + ' status=' + r.status);
    check(r, {
      [target]: x => allowed ? x.status === 200 : x.status === 0,
    });
  }
}
