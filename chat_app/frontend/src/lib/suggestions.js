import chartIcon from "../assets/suggestions/chart.svg";
import coffeeIcon from "../assets/suggestions/coffee.svg";
import documentIcon from "../assets/suggestions/document.svg";
import fruitVegetablesIcon from "../assets/suggestions/fruit-vegetables.svg";
import ticketsIcon from "../assets/suggestions/tickets.svg";

const SUGGESTIONS = [
  { id: "document", icon: documentIcon },
  { id: "mealPlan", icon: fruitVegetablesIcon },
  { id: "concert", icon: ticketsIcon },
  { id: "price", icon: chartIcon },
  { id: "morningBriefing", icon: coffeeIcon },
];

export function pickSuggestions(count) {
  const remaining = [...SUGGESTIONS];
  const picked = [];
  while (picked.length < count && remaining.length) {
    const index = Math.floor(Math.random() * remaining.length);
    picked.push(...remaining.splice(index, 1));
  }
  return picked;
}
