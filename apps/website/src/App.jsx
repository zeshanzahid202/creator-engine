import React from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { Navbar } from "./components/Navbar.jsx";
import { Footer } from "./components/Footer.jsx";

import { Home } from "./pages/Home.jsx";
import { Features } from "./pages/Features.jsx";
import { Clipping } from "./pages/Clipping.jsx";
import { Editor } from "./pages/Editor.jsx";
import { CreatorSolutions } from "./pages/CreatorSolutions.jsx";
import { AgencySolutions } from "./pages/AgencySolutions.jsx";
import { DownloadCenter } from "./pages/DownloadCenter.jsx";
import { ShowcaseGallery } from "./pages/ShowcaseGallery.jsx";
import { DocsPage } from "./pages/Docs.jsx";
import { Pricing } from "./pages/Pricing.jsx";
import { About } from "./pages/About.jsx";
import { Contact } from "./pages/Contact.jsx";
import { Login, Signup } from "./pages/Login.jsx";
import { Privacy, Terms } from "./pages/Privacy.jsx";

export default function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen flex flex-col bg-pearl-bg dark:bg-obsidian-bg text-pearl-text dark:text-obsidian-text transition-colors">
        <Navbar />
        <main className="flex-1">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/features" element={<Features />} />
            <Route path="/showcase" element={<ShowcaseGallery />} />
            <Route path="/docs" element={<DocsPage />} />
            <Route path="/clipping" element={<Clipping />} />
            <Route path="/editor" element={<Editor />} />
            <Route path="/download" element={<DownloadCenter />} />
            <Route path="/solutions/creators" element={<CreatorSolutions />} />
            <Route path="/solutions/agencies" element={<AgencySolutions />} />
            <Route path="/pricing" element={<Pricing />} />
            <Route path="/about" element={<About />} />
            <Route path="/contact" element={<Contact />} />
            <Route path="/login" element={<Login />} />
            <Route path="/signup" element={<Navigate to="/contact" replace />} />
            <Route path="/privacy" element={<Privacy />} />
            <Route path="/terms" element={<Terms />} />
          </Routes>
        </main>
        <Footer />
      </div>
    </BrowserRouter>
  );
}
