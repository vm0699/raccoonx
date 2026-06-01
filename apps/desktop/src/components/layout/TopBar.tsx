import Button from "../ui/Button";

type TopBarProps = {
  title?: string;
};

function TopBar({ title = "raccoonX" }: TopBarProps) {
  return (
    <header className="top-bar">
      <div className="brand">
        <div className="brand-mark" aria-hidden="true">
          rX
        </div>
        <div>
          <strong>{title}</strong>
          <span>AI CAD Copilot</span>
        </div>
      </div>
      <div className="top-bar-actions">
        <span className="user-label">Local Test User</span>
        <Button variant="secondary" disabled>
          Settings
        </Button>
      </div>
    </header>
  );
}

export default TopBar;
