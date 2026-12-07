import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import AppLayout from './components/layout/AppLayout';
import LoginPage from './pages/auth/LoginPage';
import RegisterPage from './pages/auth/RegisterPage';
import DashboardPage from './pages/dashboard/DashboardPage';
import EmployeesPage from './pages/EmployeesPage';
import DepartmentsPage from './pages/DepartmentsPage';
import ProfilePage from './pages/ProfilePage';
import OnboardingPage from './pages/OnboardingPage';
import TrainingPage from './pages/TrainingPage';
import PerformancePage from './pages/PerformancePage';
import AttendancePage from './pages/AttendancePage';
import PlaceholderPage from './pages/PlaceholderPage';
import LandingPage from './pages/LandingPage';

const workspacePages = import.meta.glob('./pages/workspace/*.jsx', { eager: true, import: 'default' });
function WorkspacePage({ name, title }) {
  const Page = workspacePages[`./pages/workspace/${name}.jsx`];
  return Page ? <Page /> : <PlaceholderPage title={title} />;
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          <Route element={<AppLayout />}>
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/employees" element={<EmployeesPage />} />
            <Route path="/departments" element={<DepartmentsPage />} />
            <Route path="/profile" element={<ProfilePage />} />
            <Route path="/onboarding" element={<OnboardingPage />} />
            <Route path="/documents" element={<PlaceholderPage title="Documents" />} />
            <Route path="/training" element={<TrainingPage />} />
            <Route path="/performance" element={<PerformancePage />} />
            <Route path="/attendance" element={<AttendancePage />} />
            <Route path="/calendar" element={<WorkspacePage name="Calendar" title="Calendar" />} />
            <Route path="/notifications" element={<WorkspacePage name="Notifications" title="Notifications" />} />
            <Route path="/reports" element={<WorkspacePage name="Reports" title="Reports" />} />
            <Route path="/organization" element={<WorkspacePage name="Organization" title="Organization" />} />
            <Route path="/settings" element={<WorkspacePage name="Settings" title="Settings" />} />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}
