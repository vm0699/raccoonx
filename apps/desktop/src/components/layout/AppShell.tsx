import type { ReactNode } from "react";

type AppShellProps = {
  children: ReactNode;
  variant?: "centered" | "dashboard" | "workspace";
};

function AppShell({ children, variant = "dashboard" }: AppShellProps) {
  return <main className={`app-shell app-shell-${variant}`}>{children}</main>;
}

export default AppShell;
