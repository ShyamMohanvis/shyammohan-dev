"use client";

import { motion, AnimatePresence } from "framer-motion";
import { X, Download } from "lucide-react";

const BASE_PATH = process.env.NODE_ENV === "production" ? "/personal_portfolio" : "";

interface ResumeModalProps {
    isOpen: boolean;
    onClose: () => void;
}

export default function ResumeModal({ isOpen, onClose }: ResumeModalProps) {
    return (
        <AnimatePresence>
            {isOpen && (
                <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    className="fixed inset-0 z-[100] flex items-center justify-center p-4 md:p-8"
                >
                    {/* Backdrop */}
                    <div
                        className="absolute inset-0 bg-black/60 backdrop-blur-md"
                        onClick={onClose}
                    />

                    {/* Modal Content */}
                    <motion.div
                        initial={{ opacity: 0, scale: 0.9, y: 100, filter: "blur(10px)" }}
                        animate={{ opacity: 1, scale: 1, y: 0, filter: "blur(0px)" }}
                        exit={{ opacity: 0, scale: 0.9, y: 100, filter: "blur(10px)" }}
                        transition={{ type: "spring", stiffness: 400, damping: 25, mass: 1 }}
                        className="relative w-[95vw] h-[90vh] bg-[#1a1a1a] border border-white/10 rounded-[2rem] shadow-2xl overflow-hidden flex flex-col"
                    >
                        {/* Header */}
                        <div className="flex justify-between items-center p-4 md:p-6 border-b border-white/10 bg-white/5">
                            <h2 className="text-xl font-bold text-white flex items-center gap-2">
                                <span className="w-2 h-8 bg-blue-500 rounded-full" />
                                <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-purple-400">Digital Resume</span>
                            </h2>

                            <div className="flex gap-3">
                                <a
                                    href={`${BASE_PATH}/resume.pdf`}
                                    download
                                    className="flex items-center gap-2 px-4 py-2 bg-white/10 hover:bg-white/20 text-white rounded-full text-sm font-medium transition-colors"
                                >
                                    <Download size={16} />
                                    <span className="hidden sm:inline">Download PDF</span>
                                </a>
                                <button
                                    onClick={onClose}
                                    className="p-2 bg-white/10 hover:bg-red-500/20 text-white hover:text-red-400 rounded-full transition-colors"
                                >
                                    <X size={20} />
                                </button>
                            </div>
                        </div>

                        {/* Layout: Digital Resume Content */}
                        <div className="flex-1 overflow-y-auto custom-scrollbar p-6 md:p-10 relative">
                            {/* Background Elements */}
                            <div className="absolute top-0 left-0 w-full h-full overflow-hidden pointer-events-none -z-10">
                                <div className="absolute top-[-10%] right-[-5%] w-[500px] h-[500px] bg-blue-500/5 rounded-full blur-[100px]" />
                                <div className="absolute bottom-[-10%] left-[-5%] w-[500px] h-[500px] bg-purple-500/5 rounded-full blur-[100px]" />
                            </div>

                            <div className="max-w-4xl mx-auto space-y-12">

                                {/* 1. Header Section */}
                                <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-6 border-b border-white/10 pb-8">
                                    <div>
                                        <h1 className="text-4xl md:text-5xl font-bold text-white tracking-tight mb-2">
                                            Shyam Mohan
                                            <span className="text-blue-400">.</span>
                                        </h1>
                                        <p className="text-xl text-gray-400 font-light">Full Stack Developer & AI Enthusiast</p>
                                    </div>
                                    <div className="flex flex-col gap-2 text-sm text-gray-400 text-right">
                                        <a href="mailto:shyammohanvis@gmail.com" className="hover:text-white transition-colors">shyammohanvis@gmail.com</a>
                                        <a href="tel:+916394749683" className="hover:text-white transition-colors">+91 6394749683</a>
                                        <div className="flex gap-4 justify-end mt-2">
                                            <SocialIcon href="https://linkedin.com/in/shyam-mohan-vishwakarma" icon="Lik" />
                                            <SocialIcon href="https://github.com/ShyamMohanvis" icon="Git" />
                                            <SocialIcon href="https://leetcode.com/u/shyamm__1/" icon="LC" />
                                        </div>
                                    </div>
                                </div>

                                {/* 2. Professional Summary */}
                                <section>
                                    <h3 className="section-title">Summary</h3>
                                    <p className="text-gray-300 leading-relaxed text-lg">
                                        Passionate Full Stack Developer with expertise in the MERN stack and Next.js.
                                        Proven track record in building scalable applications, winning hackathons, and solving complex DSA problems (300+ LeetCode).
                                        Dedicated to crafting intuitive digital experiences with a focus on performance and design.
                                    </p>
                                </section>

                                <div className="grid grid-cols-1 md:grid-cols-3 gap-12">

                                    {/* Left Column: Experience & Education */}
                                    <div className="md:col-span-2 space-y-12">
                                        <section>
                                            <h3 className="section-title">Experience</h3>
                                            <div className="space-y-8">
                                                <ResumeItem
                                                    title="Machine Learning Intern"
                                                    org="EliteTech Systems"
                                                    date="Jul - Aug 2025"
                                                    desc="Developed predictive models using Python and Scikit-learn. Optimized data processing pipelines reducing latency by 20%."
                                                />
                                                <ResumeItem
                                                    title="Full Stack Developer"
                                                    org="Freelance / Projects"
                                                    date="2023 - Present"
                                                    desc="Built and deployed multiple production-ready applications including a Hotel Management System and AI Resume Builder."
                                                />
                                            </div>
                                        </section>

                                        <section>
                                            <h3 className="section-title">Projects</h3>
                                            <div className="space-y-8">
                                                <ResumeItem
                                                    title="CIVIC LENS AI"
                                                    org="Hackathon Winner (2nd Runner Up)"
                                                    date="2026"
                                                    desc="AI-powered community issue reporting platform. Integrated geolocation and image recognition for automated ticket classification."
                                                />
                                                <ResumeItem
                                                    title="NamasteStay"
                                                    org="Full Stack App"
                                                    date="2025"
                                                    desc="Comprehensive hotel booking platform with real-time availability, secure payments, and admin dashboard."
                                                />
                                                <ResumeItem
                                                    title="DigiMARG"
                                                    org="SIH 2025"
                                                    date="2025"
                                                    desc="Smart transportation solution for rural connectivity using GPS tracking and offline-first architecture."
                                                />
                                            </div>
                                        </section>
                                    </div>

                                    {/* Right Column: Skills & Education */}
                                    <div className="space-y-12">
                                        <section>
                                            <h3 className="section-title">Education</h3>
                                            <div className="space-y-6">
                                                <div className="glass-panel p-4 rounded-xl">
                                                    <h4 className="font-bold text-white">B.Tech CSE (AI & ML)</h4>
                                                    <p className="text-blue-400 text-sm">NIET, Greater Noida</p>
                                                    <div className="flex justify-between items-center mt-2">
                                                        <span className="text-xs text-gray-500">2023 - 2027</span>
                                                        <span className="text-xs px-2 py-1 rounded bg-white/10 text-white font-mono">CGPA: 8.0</span>
                                                    </div>
                                                </div>
                                                <div className="glass-panel p-4 rounded-xl opacity-80">
                                                    <h4 className="font-bold text-white">Class XII</h4>
                                                    <p className="text-blue-400 text-sm">CBSE Board</p>
                                                    <span className="text-xs text-gray-500 block mt-1">2021 - 2022</span>
                                                </div>
                                            </div>
                                        </section>

                                        <section>
                                            <h3 className="section-title">Skills</h3>
                                            <div className="flex flex-wrap gap-2">
                                                {["React", "Next.js", "Node.js", "TypeScript", "Tailwind", "MongoDB", "Java", "Python", "C++", "Git", "Framer Motion"].map(skill => (
                                                    <span key={skill} className="px-3 py-1 bg-blue-500/10 border border-blue-500/20 rounded-lg text-blue-300 text-sm">
                                                        {skill}
                                                    </span>
                                                ))}
                                            </div>
                                        </section>

                                        <section>
                                            <h3 className="section-title">Recognitions</h3>
                                            <div className="space-y-3">
                                                <div className="flex items-center gap-3 text-sm text-gray-300">
                                                    <span className="w-1.5 h-1.5 rounded-full bg-yellow-400" />
                                                    Top 3 Global AI Summit Hackathon
                                                </div>
                                                <div className="flex items-center gap-3 text-sm text-gray-300">
                                                    <span className="w-1.5 h-1.5 rounded-full bg-blue-400" />
                                                    300+ LeetCode Problems Solved
                                                </div>
                                                <div className="flex items-center gap-3 text-sm text-gray-300">
                                                    <span className="w-1.5 h-1.5 rounded-full bg-green-400" />
                                                    Infosys Springboard Certified
                                                </div>
                                            </div>
                                        </section>
                                    </div>
                                </div>

                            </div>

                            {/* Footer Note */}
                            <div className="mt-16 pt-8 border-t border-white/5 text-center text-gray-500 text-sm">
                                <p>Designed efficiently with React & Tailwind CSS</p>
                            </div>
                        </div>

                        <style jsx>{`
              .section-title {
                @apply text-sm font-bold uppercase tracking-widest text-blue-400 mb-6 flex items-center gap-2;
              }
              .section-title::after {
                content: '';
                @apply flex-1 h-px bg-gradient-to-r from-blue-500/30 to-transparent;
              }
            `}</style>
                    </motion.div>
                </motion.div>
            )}
        </AnimatePresence>
    );
}

function ResumeItem({ title, org, date, desc }: { title: string, org: string, date: string, desc: string }) {
    return (
        <div className="relative pl-6 border-l border-white/10 hover:border-blue-500/50 transition-colors group">
            <div className="absolute left-[-5px] top-1.5 w-2.5 h-2.5 rounded-full bg-gray-800 border border-gray-600 group-hover:bg-blue-500 group-hover:border-blue-400 transition-colors" />
            <div className="flex flex-wrap justify-between items-baseline mb-1">
                <h4 className="text-lg font-bold text-white group-hover:text-blue-300 transition-colors">{title}</h4>
                <span className="text-xs font-mono text-gray-500">{date}</span>
            </div>
            <p className="text-sm text-blue-400 mb-2">{org}</p>
            <p className="text-sm text-gray-400 leading-relaxed max-w-2xl">{desc}</p>
        </div>
    );
}

function SocialIcon({ href, icon }: { href: string, icon: string }) {
    return (
        <a
            href={href}
            target="_blank"
            rel="noopener noreferrer"
            className="w-8 h-8 flex items-center justify-center rounded-lg bg-white/5 hover:bg-white/10 hover:text-white transition-colors border border-white/5 text-xs font-bold"
        >
            {icon}
        </a>
    );
}
