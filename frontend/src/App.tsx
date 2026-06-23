import { Routes, Route, Navigate } from "react-router-dom";
import { B2BLayout } from "./components/shared/B2BLayout";
import { B2CLayout } from "./components/shared/B2CLayout";
import { FleetPage } from "./pages/b2b/FleetPage";
import { PazientiPage } from "./pages/b2b/PazientiPage";
import { PolizzePage } from "./pages/b2b/PolizzePage";
import { AuditPage } from "./pages/b2b/AuditPage";
import { HomePage } from "./pages/b2c/HomePage";
import { ImpostazioniPage } from "./pages/b2c/ImpostazioniPage";

// Placeholder pages — filled in as backend APIs complete
const ReportPage = () => <div className="p-6 text-muted-foreground">Report — in arrivo</div>;
const AdminPage = () => <div className="p-6 text-muted-foreground">Admin — in arrivo</div>;
const SessioniPage = () => <div className="p-6 text-muted-foreground">Sessioni — in arrivo</div>;
const NoleggioPage = () => <div className="p-6 text-muted-foreground">Il mio Noleggio — in arrivo</div>;
const ConsigliPage = () => <div className="p-6 text-muted-foreground">Consigli medico — in arrivo</div>;

export default function App() {
  return (
    <Routes>
      {/* B2B — operatore: /b2b/* */}
      <Route path="/b2b" element={<B2BLayout />}>
        <Route index element={<Navigate to="/b2b/fleet" replace />} />
        <Route path="fleet" element={<FleetPage />} />
        <Route path="pazienti" element={<PazientiPage />} />
        <Route path="polizze" element={<PolizzePage />} />
        <Route path="report" element={<ReportPage />} />
        <Route path="admin" element={<AdminPage />} />
        <Route path="audit" element={<AuditPage />} />
      </Route>

      {/* B2C — paziente: / */}
      <Route path="/" element={<B2CLayout />}>
        <Route index element={<HomePage />} />
        <Route path="sessioni" element={<SessioniPage />} />
        <Route path="noleggio" element={<NoleggioPage />} />
        <Route path="consigli" element={<ConsigliPage />} />
        <Route path="impostazioni" element={<ImpostazioniPage />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
