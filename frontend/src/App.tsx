import Work from "./pages/Work";
import AllControls from "./pages/Matrix";
import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { BrowserRouter, Navigate, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import { api, auth, type User } from "./api";
import { ToastProvider, Loading } from "./components/ui";
import { TopNav, TopNavHeading, TopNavItem } from "@astryxdesign/core/TopNav";
import { Avatar } from "@astryxdesign/core/Avatar";
import { Badge } from "@astryxdesign/core/Badge";
import { Button } from "@astryxdesign/core/Button";
import Login from "./pages/Login";
import Engagements from "./pages/Engagements";
import Home from "./pages/Home";
import EngagementPage from "./pages/Engagement";
import ControlWorkspace from "./pages/ControlWorkspace";
import AuditLogPage from "./pages/AuditLog";
import UsersPage from "./pages/Users";
import LibraryPage from "./pages/Library";

type AuthCtx = { user: User | null; setUser: (u: User | null) => void };
const Ctx = createContext<AuthCtx>({ user: null, setUser: () => {} });
export const useUser = () => useContext(Ctx).user!;
export const useAuth = () => useContext(Ctx);
export const can = (u: User, min: "viewer" | "preparer" | "reviewer" | "manager" | "admin") =>
  ["viewer", "preparer", "reviewer", "manager", "admin"].indexOf(u.role) >=
  ["viewer", "preparer", "reviewer", "manager", "admin"].indexOf(min);

function Shell({ children }: { children: ReactNode }) {
  const { user, setUser } = useAuth();
  const nav = useNavigate();
  const compact = useLocation().pathname.startsWith("/controls/");
  const [health, setHealth] = useState<{ ai_provider: string; model: string }>();
  useEffect(() => { api.get("/health").then(setHealth).catch(() => {}); }, []);
  if (!user) return <Navigate to="/login" />;
  const path = useLocation().pathname;
  const go = (to: string) => () => nav(to);
  const items: [string, string][] = [
    ["/home", "Dashboard"], ["/engagements", "Engagements"], ["/matrix", "Controls"],
    ["/work", "My work"], ["/library", "Control library"],
  ];
  if (can(user, "manager")) items.push(["/audit", "Audit trail"]);
  if (user.role === "admin") items.push(["/users", "Users"]);
  return (
    <div className={`shell ${compact ? "compact" : ""}`}>
      <TopNav
        heading={<TopNavHeading heading="ControlLens" />}
        endContent={
          <div className="nav-end">
            {health && (
              <Badge
                variant={health.ai_provider === "mock" ? "warning" : "success"}
                label={health.ai_provider === "mock" ? "Offline demo" : health.model}
              />
            )}
            <Avatar name={user.name} size="sm" tooltip={`${user.name} (${user.role})`} />
            <Button
              label="Sign out"
              variant="ghost"
              size="sm"
              clickAction={() => { auth.set(null); setUser(null); nav("/login"); }}
            />
          </div>
        }
      >
        {items.map(([to, lbl]) => (
          <TopNavItem key={to} label={lbl} isSelected={path.startsWith(to)} onClick={go(to)} />
        ))}
      </TopNav>
      <main className="main">{children}</main>
    </div>
  );
}


export default function App() {
  const [user, setUser] = useState<User | null>(null);
  const [ready, setReady] = useState(false);
  useEffect(() => {
    if (!auth.token) { setReady(true); return; }
    api.get<User>("/auth/me").then(setUser).catch(() => auth.set(null)).finally(() => setReady(true));
  }, []);
  if (!ready) return <Loading />;
  const S = (el: ReactNode) => <Shell>{el}</Shell>;
  return (
    <Ctx.Provider value={{ user, setUser }}>
      <ToastProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={user ? <Navigate to="/home" /> : <Login />} />
            <Route path="/matrix" element={S(<AllControls />)} />
            <Route path="/work" element={S(<Work />)} />
            <Route path="/home" element={S(<Home />)} />
            <Route path="/engagements" element={S(<Engagements />)} />
            <Route path="/engagements/:eid" element={S(<EngagementPage />)} />
            <Route path="/controls/:cid" element={S(<ControlWorkspace />)} />
            <Route path="/library" element={S(<LibraryPage />)} />
            <Route path="/audit" element={S(<AuditLogPage />)} />
            <Route path="/users" element={S(<UsersPage />)} />
            <Route path="*" element={<Navigate to={user ? "/home" : "/login"} />} />
          </Routes>
        </BrowserRouter>
      </ToastProvider>
    </Ctx.Provider>
  );
}
