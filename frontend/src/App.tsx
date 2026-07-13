import { Routes, Route, Navigate } from "react-router-dom";
import { RequireAuth } from "./components/shared/RequireAuth";
import { B2BLayout } from "./components/shared/B2BLayout";
import { B2CLayout } from "./components/shared/B2CLayout";
import { LoginPage } from "./pages/LoginPage";
import { FleetPage } from "./pages/b2b/FleetPage";
import { PazientiPage } from "./pages/b2b/PazientiPage";
import { PolizzePage } from "./pages/b2b/PolizzePage";
import { AuditPage } from "./pages/b2b/AuditPage";
import { AdminPage } from "./pages/b2b/AdminPage";
import { DettaglioSessionePage } from "./pages/b2b/DettaglioSessionePage";
import { DiagnosticaRobotPage } from "./pages/b2b/DiagnosticaRobotPage";
import { ReportPage } from "./pages/b2b/ReportPage";
import { ManutenzioniPage } from "./pages/b2b/ManutenzioniPage";
import { PazienteDettaglioPage } from "./pages/b2b/PazienteDettaglioPage";
import { HomePage } from "./pages/b2c/HomePage";
import { ImpostazioniPage } from "./pages/b2c/ImpostazioniPage";
import { SessioniPage } from "./pages/b2c/SessioniPage";
import { ConsigliPage } from "./pages/b2c/ConsigliPage";
import { NoleggioPage } from "./pages/b2c/NoleggioPage";
import { PreAddebitoPage } from "./pages/b2c/PreAddebitoPage";

export default function App() {
  return (
    <Routes>
      {/* Public */}
      <Route path="/login" element={<LoginPage />} />

      {/* Protected */}
      <Route element={<RequireAuth />}>
        {/* B2B — operatore: /b2b/* */}
        <Route path="/b2b" element={<B2BLayout />}>
          <Route index element={<Navigate to="/b2b/fleet" replace />} />
          <Route path="fleet" element={<FleetPage />} />
          <Route path="pazienti" element={<PazientiPage />} />
          <Route path="polizze" element={<PolizzePage />} />
          <Route path="report" element={<ReportPage />} />
          <Route path="admin" element={<AdminPage />} />
          <Route path="audit" element={<AuditPage />} />
          <Route path="sessioni/:id" element={<DettaglioSessionePage />} />
          <Route path="robot/:id" element={<DiagnosticaRobotPage />} />
          <Route path="manutenzioni" element={<ManutenzioniPage />} />
          <Route path="pazienti/:id" element={<PazienteDettaglioPage />} />
        </Route>

        {/* B2C — paziente: / */}
        <Route path="/" element={<B2CLayout />}>
          <Route index element={<HomePage />} />
          <Route path="sessioni" element={<SessioniPage />} />
          <Route path="noleggio" element={<NoleggioPage />} />
          <Route path="pre-addebito" element={<PreAddebitoPage />} />
          <Route path="consigli" element={<ConsigliPage />} />
          <Route path="impostazioni" element={<ImpostazioniPage />} />
        </Route>
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
