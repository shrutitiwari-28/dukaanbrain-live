export const LANGUAGES = [
  { code: 'en-IN', label: 'English' },
  { code: 'hi-IN', label: 'हिन्दी' },
  { code: 'mr-IN', label: 'मराठी' },
];

export const SAMPLE_COMMANDS = {
  'en-IN': ['Ramesh bought 2 kg rice for ₹120 on credit', 'Sunita paid back ₹250', 'Sold 3 packets Parle-G in cash', 'Electricity bill 800 rupees expense'],
  'hi-IN': ['रमेश ने 2 किलो चावल 120 रुपये उधार लिया', 'सुनीता ने 250 रुपये जमा किए', '2 लीटर दूध नकद बेचा'],
  'mr-IN': ['मीना ने 1 किलो साखर उधार घेतली', 'फरीद ने 90 रुपये परत दिले', '3 किलो तांदूळ विकला'],
};

export const SAMPLE_QUESTIONS = ['What is my profit this week?', 'Who owes me the most?', 'Which items are low on stock?'];

export const INTENT_LABELS = { sale: 'Sale', payment: 'Khata repayment', purchase: 'Stock purchase', expense: 'Expense' };
export const PAY_LABELS = { cash: 'Cash', upi: 'UPI (record only)', credit: 'On credit (Khata)', partial: 'Part payment' };

export const rupee = (n) => '₹' + Number(n || 0).toLocaleString('en-IN', { maximumFractionDigits: 2 });
