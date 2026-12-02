/** Candidate screening logic for an isolated entry-page prototype.
 * Production adoption requires professor approval and a matching native Form route.
 */
function screeningDecision(consent, answers) {
  if (consent !== 'Yes') return 'EXIT_NO_RESERVATION';
  if (!Array.isArray(answers) || answers.length !== 4) return 'INCOMPLETE';
  if (answers.some(answer => answer === 'No')) return 'EXIT_NO_RESERVATION';
  if (answers.some(answer => answer !== 'Yes')) return 'INCOMPLETE';
  return 'ASSIGN';
}

function gateAssignment(consent, answers, reserve) {
  const decision = screeningDecision(consent, answers);
  return decision === 'ASSIGN' ? reserve() : {decision};
}

if (typeof module !== 'undefined') module.exports = {screeningDecision, gateAssignment};
