"use client";

import { motion } from "framer-motion";
import { useRef } from "react";
import {
  GraduationCap,
  Briefcase,
  Trophy,
  Star
} from "lucide-react";

const TIMELINE_DATA = [
  {
    year: "January 2026",
    title: "Global AI Summit Hackathon - 2nd Runner-Up",
    org: "GLA University & TATA Advanced Systems Limited",
    description: "Ranked Top 3 among 1000+ teams. Built CIVIC LENS AI, a civic-tech platform with AI image classification and smart routing.",
    type: "achievement",
    icon: Trophy,
    color: "text-yellow-400"
  },
  {
    year: "Jul 2025 – Aug 2025",
    title: "Machine Learning Intern",
    org: "EliteTech Intern",
    description: "Built and evaluated ML models using Scikit-learn. Focused on data preprocessing and supervised model training.",
    type: "work",
    icon: Briefcase,
    color: "text-blue-400"
  },
  {
    year: "2023 – 2027",
    title: "B.Tech in CSE (AI & ML)",
    org: "NIET, Greater Noida",
    description: "Specialization in AI & ML. Current CGPA: 8.0. Strong foundations in DSA and OOP.",
    type: "education",
    icon: GraduationCap,
    color: "text-purple-400"
  },
  {
    year: "Nov 2025 – Dec 2025",
    title: "Built DigiMARG",
    org: "Smart India Hackathon 2025",
    description: "Developed a real-time bus tracking system with live location updates using React, Firebase, and Leaflet.",
    type: "milestone",
    icon: Star,
    color: "text-cyan-400"
  },
  {
    year: "2021 – 2022",
    title: "Class XII (CBSE)",
    org: "Urmil Unique Central Academy",
    description: "Completed Higher Secondary Education with focus on Science and Mathematics.",
    type: "education",
    icon: GraduationCap,
    color: "text-purple-400"
  },
  {
    year: "2019 – 2020",
    title: "Class X (CBSE)",
    org: "Don Bosco School",
    description: "Completed Secondary Education with excellence.",
    type: "education",
    icon: GraduationCap,
    color: "text-purple-400"
  },
];

export default function Timeline() {
  const containerRef = useRef<HTMLDivElement>(null);

  return (
    <section className="relative z-20 py-24 px-4 md:px-8 lg:px-12" id="journey">
      {/* Background Ambience */}
      <div className="absolute top-0 left-0 w-full h-full overflow-hidden pointer-events-none">
        <div className="absolute top-[30%] left-[20%] w-[600px] h-[600px] bg-blue-600/5 rounded-full blur-[120px]" />
      </div>

      <div className="max-w-5xl mx-auto relative z-10">
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.8 }}
          className="text-center mb-20"
        >
          <h2 className="text-5xl md:text-7xl font-bold text-white mb-6 tracking-tight">
            My <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-purple-400">Journey</span>
          </h2>
          <p className="text-xl text-gray-400 max-w-2xl mx-auto leading-relaxed">
            From first lines of code to building complex systems.
          </p>
        </motion.div>

        <div ref={containerRef} className="relative">
          {/* Vertical Line */}
          <div className="absolute left-8 md:left-1/2 top-0 bottom-0 w-px bg-gradient-to-b from-transparent via-white/20 to-transparent transform md:-translate-x-1/2" />

          <div className="space-y-12">
            {TIMELINE_DATA.map((item, index) => (
              <TimelineItem key={index} item={item} index={index} />
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

function TimelineItem({ item, index }: { item: any; index: number }) {
  const isEven = index % 2 === 0;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-50px" }}
      transition={{ duration: 0.5, delay: index * 0.1 }}
      className={`relative flex items-center ${isEven ? "md:flex-row" : "md:flex-row-reverse"}`}
    >
      {/* Spacer for desktop layout */}
      <div className="hidden md:block w-1/2" />

      {/* Point on Line */}
      <div className="absolute left-8 md:left-1/2 w-12 h-12 rounded-full glass-panel border border-white/20 flex items-center justify-center transform -translate-x-1/2 z-10 shadow-[0_0_20px_rgba(59,130,246,0.3)]">
        <item.icon className={`w-5 h-5 ${item.color}`} />
      </div>

      {/* Content Card */}
      <div className={`w-full md:w-1/2 pl-20 md:pl-0 ${isEven ? "md:pr-12 md:text-right" : "md:pl-12 md:text-left"}`}>
        <div className="group relative p-6 glass-card rounded-3xl hover:border-white/20 transition-all duration-300">
          <div className={`flex flex-col ${isEven ? "md:items-end" : "md:items-start"} mb-3`}>
            <span className={`text-xs font-bold px-3 py-1 rounded-full mb-3 bg-white/5 border border-white/10 ${item.color}`}>
              {item.year}
            </span>
            <h3 className="text-xl font-bold text-white group-hover:text-blue-300 transition-colors">
              {item.title}
            </h3>
          </div>

          <p className="text-purple-300 font-medium text-sm mb-2">{item.org}</p>
          <p className="text-gray-400 text-sm leading-relaxed">{item.description}</p>
        </div>
      </div>
    </motion.div>
  );
}
