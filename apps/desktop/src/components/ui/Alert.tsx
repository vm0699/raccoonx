import type { ReactNode } from "react";

type AlertProps = {
  children: ReactNode;
  tone?: "info" | "warning" | "error" | "success";
};

function Alert({ children, tone = "info" }: AlertProps) {
  return <div className={`alert alert-${tone}`}>{children}</div>;
}

export default Alert;
