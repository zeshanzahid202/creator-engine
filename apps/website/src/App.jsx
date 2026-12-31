import React from "react";
import { BrowserRouter, Routes, Route, Navigate, Link } from "react-router-dom";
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
            <Route path="*" element={
              <div className="py-28 max-w-xl mx-auto px-6 text-center space-y-5">
                <div className="font-mono text-xs tracking-widest uppercase text-pearl-accent dark:text-obsidian-accent">404 · Page Not Found</div>
                <h1 className="font-serif text-4xl font-bold text-pearl-text dark:text-white">That route does not exist.</h1>
                <p className="text-sm text-pearl-muted dark:text-obsidian-muted">Return to Creator Engine or request a private technical preview.</p>
                <div className="flex justify-center gap-3 pt-2">
                  <Link to="/" className="px-5 py-2 rounded-full text-sm font-semibold border border-pearl-border dark:border-obsidian-border">Home</Link>
                  <Link to="/contact" className="px-5 py-2 rounded-full text-sm font-semibold bg-pearl-accent dark:bg-obsidian-accent text-white">Request a Private Demo</Link>
                </div>
              </div>
            } />
          </Routes>
        </main>
        <Footer />
      </div>
    </BrowserRouter>
  );
}
