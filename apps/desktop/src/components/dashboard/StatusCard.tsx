import Button from "../ui/Button";
import Card from "../ui/Card";

function StatusCard() {
  return (
    <Card className="status-card">
      <div>
        <span className="section-kicker">FreeCAD status</span>
        <h3>FreeCAD not connected</h3>
        <p>Local CAD execution will be configured in a later phase.</p>
      </div>
      <Button variant="secondary" disabled>
        Configure later
      </Button>
    </Card>
  );
}

export default StatusCard;
