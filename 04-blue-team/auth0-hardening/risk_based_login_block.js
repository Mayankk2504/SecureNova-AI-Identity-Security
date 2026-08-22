/**
 * SecureNova Project 4
 * Risk-based Auth0 Post-Login control.
 *
 * High-risk identities are denied before token issuance.
 */
exports.onExecutePostLogin = async (event, api) => {
  const appMetadata =
    event.user.app_metadata || {};

  const riskLevel =
    String(appMetadata.risk_level || "normal")
      .toLowerCase();

  console.log(
    `SecureNova risk evaluation: user=${event.user.user_id}, ` +
    `risk_level=${riskLevel}`
  );

  if (riskLevel === "high") {
    api.access.deny(
      "SecureNova blocked login: custom high-risk identity condition."
    );

    return;
  }

  console.log(
    "SecureNova risk evaluation: login allowed."
  );
};