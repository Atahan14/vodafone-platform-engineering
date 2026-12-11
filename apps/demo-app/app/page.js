export const dynamic = "force-dynamic";

export default function Home() {
  return (
    <main>
      <h1>Platform Engineering Demo</h1>
      <p>Self-service onboarding successful.</p>
      <p>Environment: {process.env.APP_ENV}</p>
      <p>Application: demo-app</p>
      <p>Managed by ArgoCD and GitOps.</p>
    </main>
  );
}
