"use client";

import { motion } from "framer-motion";
import { Trophy, Medal, Rocket, BookOpen } from "lucide-react";

const STATS = [
  {
    icon: Trophy,
    number: "300+",
    label: "LeetCode Problems",
    description: "Solved across all difficulty levels",
    color: "text-yellow-400"
  },
  {
    icon: Medal,
    number: "Top 3",
    label: "Hackathon Rank",
    description: "Among 1000+ teams (Global AI Summit)",
    color: "text-blue-400"
  },
  {
    icon: Rocket,
    number: "4+",
    label: "Production Apps",
    description: "Deployed and live projects",
    color: "text-purple-400"
  },
  {
    icon: BookOpen,
    number: "7",
    label: "Certifications",
    description: "Professional & Infosys Springboard",
    color: "text-green-400"
  },
];

export default function Achievements() {
  return (
    <section className="relative z-20 py-24 px-4 md:px-8 lg:px-12" id="achievements">
      {/* Background Ambience */}
      <div className="absolute top-0 left-0 w-full h-full overflow-hidden pointer-events-none">
        <div className="absolute bottom-[20%] right-[10%] w-[500px] h-[500px] bg-blue-600/5 rounded-full blur-[120px]" />
        <div className="absolute top-[10%] left-[10%] w-[500px] h-[500px] bg-purple-600/5 rounded-full blur-[100px]" />
      </div>

      <div className="max-w-7xl mx-auto relative z-10">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-5xl md:text-7xl font-bold text-white mb-6 tracking-tight">
            Achievements & <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-purple-400">Stats</span>
          </h2>
          <p className="text-xl text-gray-400 max-w-2xl mx-auto leading-relaxed">
            Consistent effort in problem-solving, hackathons, and building production-grade applications
          </p>
        </motion.div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {STATS.map((stat, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: index * 0.1, duration: 0.5 }}
              whileHover={{ y: -5 }}
              className="glass-card p-8 rounded-3xl flex flex-col items-center text-center hover:border-white/20"
            >
              {/* Icon */}
              <div className={`p-4 rounded-full bg-white/5 border border-white/10 mb-6 ${stat.color} ring-1 ring-white/5 shadow-inner`}>
                <stat.icon size={32} />
              </div>

              {/* Number */}
              <h3 className="text-4xl font-bold text-white mb-2">
                {stat.number}
              </h3>

              {/* Label */}
              <p className={`font-semibold text-lg mb-2 ${stat.color}`}>
                {stat.label}
              </p>

              {/* Description */}
              <p className="text-gray-400 text-sm">
                {stat.description}
              </p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
