import { useState } from "react";
import AppShell from "../components/layout/AppShell";
import Button from "../components/ui/Button";
import Card from "../components/ui/Card";
import { localLogin } from "../services/authService";
import type { UserProfile } from "../types/auth";

type LoginPageProps = {
  onContinue: (user: UserProfile) => void;
};

function LoginPage({ onContinue }: LoginPageProps) {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleContinue = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await localLogin();
      onContinue(response.user);
    } catch (loginError) {
      setError(
        loginError instanceof Error
          ? loginError.message
          : "Backend is not running. Start FastAPI on http://localhost:8000 and try again.",
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <AppShell variant="centered">
      <Card className="login-card">
        <div className="login-brand">
          <div className="brand-mark brand-mark-large" aria-hidden="true">
            rX
          </div>
          <div>
            <h1>raccoonX</h1>
            <p>AI CAD Copilot</p>
          </div>
        </div>
        <p className="login-description">
          Generate editable CAD models from prompts and sketches.
        </p>
        <Button className="login-button" disabled={isLoading} onClick={handleContinue}>
          {isLoading ? "Connecting..." : "Continue as Local Test User"}
        </Button>
        {error ? <div className="error-message">{error}</div> : null}
        <p className="future-note">Google login and cloud sync coming later.</p>
      </Card>
    </AppShell>
  );
}

export default LoginPage;
