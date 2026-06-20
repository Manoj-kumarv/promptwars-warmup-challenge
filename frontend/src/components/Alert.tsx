interface AlertProps {
  type: "error" | "success" | "info" | "warning";
  message: string;
}

export default function Alert({ type, message }: AlertProps) {
  const icons = {
    error: "❌",
    success: "✅",
    info: "ℹ️",
    warning: "⚠️",
  };
  return (
    <div
      className={`alert alert-${type}`}
      role="alert"
      aria-live="assertive"
      aria-atomic="true"
    >
      <span aria-hidden="true">{icons[type]}</span> {message}
    </div>
  );
}
