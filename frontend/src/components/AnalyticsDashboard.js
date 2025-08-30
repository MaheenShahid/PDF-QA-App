// import React from "react";
// import { Box, Typography } from "@mui/material";
// import { PieChart, Pie, Cell, Legend } from "recharts";

// const data = [
//   { name: "Answered", value: 40 },
//   { name: "Pending", value: 60 },
// ];

// const COLORS = ["#0088FE", "#FF8042"];

// export default function AnalyticsDashboard() {
//   return (
//     <Box sx={{ mt: 2 }}>
//       <Typography variant="h6">Question Stats</Typography>
//       <PieChart width={200} height={200}>
//         <Pie data={data} dataKey="value" nameKey="name" outerRadius={80} fill="#8884d8">
//           {data.map((entry, index) => <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />)}
//         </Pie>
//         <Legend />
//       </PieChart>
//     </Box>
//   );
// }
