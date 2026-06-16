import Header from "./Header";

export default function PageShell({
  title,
  subtitle,
  children,
}: {
  title: string;
  subtitle?: string;
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen">
      <Header title={title} subtitle={subtitle} />
      <main className="px-5 py-6 lg:px-8 lg:py-8">{children}</main>
    </div>
  );
}
