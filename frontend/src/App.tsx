import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { getToken } from "./api/client";
import { Layout } from "./components/Layout";
import { AllItemsPage } from "./pages/AllItemsPage";
import { BrowsePage } from "./pages/BrowsePage";
import { FlaggedPage } from "./pages/FlaggedPage";
import { LoginPage } from "./pages/LoginPage";
import { UploadPage } from "./pages/UploadPage";

const queryClient = new QueryClient({
  defaultOptions: { queries: { staleTime: 30_000, retry: 1 } },
});

export default function App() {
  const [authed, setAuthed] = useState(() => getToken() !== null);

  useEffect(() => {
    const onLogout = () => setAuthed(false);
    window.addEventListener("ledger-logout", onLogout);
    return () => window.removeEventListener("ledger-logout", onLogout);
  }, []);

  if (!authed) return <LoginPage onLoggedIn={() => setAuthed(true)} />;

  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout onLogout={() => setAuthed(false)} />}>
            <Route index element={<BrowsePage />} />
            <Route path="flagged" element={<FlaggedPage />} />
            <Route path="items" element={<AllItemsPage />} />
            <Route path="upload" element={<UploadPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
