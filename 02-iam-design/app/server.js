const express = require("express");
const session = require("express-session");
const crypto = require("crypto");
require("dotenv").config();
const { createRemoteJWKSet, jwtVerify } = require("jose");

const app = express();
app.set("trust proxy", 1);

const {
  AUTH0_DOMAIN,
  AUTH0_CLIENT_ID,
  AUTH0_CLIENT_SECRET,
  AUTH0_AUDIENCE,
  BASE_URL,
  SESSION_SECRET,
  PORT
} = process.env;

const JWKS = createRemoteJWKSet(
  new URL(`https://${AUTH0_DOMAIN}/.well-known/jwks.json`)
);

// Session configuration
app.use(
  session({
    secret: SESSION_SECRET,
    resave: false,
    saveUninitialized: false,
    proxy: true,
    cookie: {
      secure: true,
      sameSite: "lax"
    }
  })
);

// Convert data into PKCE-compatible Base64URL format
function base64url(buffer) {
  return buffer
    .toString("base64")
    .replace(/\+/g, "-")
    .replace(/\//g, "_")
    .replace(/=/g, "");
}

// Decode JWT payload for demonstration purposes
function decodeJwt(token) {
  const payload = token.split(".")[1];

  return JSON.parse(
    Buffer.from(payload, "base64url").toString("utf8")
  );
}

// ----------------------------------------------------
// HOME PAGE
// ----------------------------------------------------

app.get("/", (req, res) => {
  const loggedIn = Boolean(req.session.accessToken);

  res.send(`
    <!DOCTYPE html>
    <html>
    <head>
      <title>SecureNova AI Chat Service</title>
    </head>

    <body style="font-family:Arial; max-width:800px; margin:50px auto">

      <h1>SecureNova AI Chat Service</h1>

      <h3>AI Identity Security Capstone</h3>

      <p>
        Authentication:
        <strong>${loggedIn ? "Authenticated" : "Not Authenticated"}</strong>
      </p>

      <hr>

      <h3>OAuth 2.0 + PKCE Demonstration</h3>

      <p><a href="/login">Login with Auth0</a></p>

      <p><a href="/token">View Decoded Access Token</a></p>

      <p><a href="/api/read">Test READ Endpoint</a></p>

      <p><a href="/api/admin">Test ADMIN Endpoint</a></p>

    </body>
    </html>
  `);
});

// ----------------------------------------------------
// AUTH0 LOGIN + PKCE
// ----------------------------------------------------

app.get("/login", (req, res) => {

  // Generate PKCE code verifier
  const codeVerifier = base64url(
    crypto.randomBytes(32)
  );

  // Generate SHA256 code challenge
  const codeChallenge = base64url(
    crypto
      .createHash("sha256")
      .update(codeVerifier)
      .digest()
  );

  // OAuth state protects against CSRF
  const state = base64url(
    crypto.randomBytes(16)
  );

  // Store verifier and state in session
  req.session.codeVerifier = codeVerifier;
  req.session.oauthState = state;

  const authorizationParameters =
    new URLSearchParams({
      response_type: "code",
      client_id: AUTH0_CLIENT_ID,
      redirect_uri: `${BASE_URL}/callback`,

      // Request only user-level permission initially
      scope: "openid profile email offline_access read",

      audience: AUTH0_AUDIENCE,

      state: state,

      code_challenge: codeChallenge,
      code_challenge_method: "S256"
    });

  const authorizationURL =
    `https://${AUTH0_DOMAIN}/authorize?${authorizationParameters}`;

  res.redirect(authorizationURL);
});

// ----------------------------------------------------
// AUTH0 CALLBACK
// ----------------------------------------------------

app.get("/callback", async (req, res) => {

  try {

    const { code, state } = req.query;

    // Validate OAuth state
    if (!code || state !== req.session.oauthState) {
      return res
        .status(400)
        .send("Invalid authorization response or OAuth state.");
    }

    // Exchange authorization code + PKCE verifier for tokens
    const tokenResponse = await fetch(
      `https://${AUTH0_DOMAIN}/oauth/token`,
      {
        method: "POST",

        headers: {
          "Content-Type": "application/json"
        },

        body: JSON.stringify({
          grant_type: "authorization_code",

          client_id: AUTH0_CLIENT_ID,
          client_secret: AUTH0_CLIENT_SECRET,

          code: code,

          redirect_uri: `${BASE_URL}/callback`,

          code_verifier: req.session.codeVerifier
        })
      }
    );

    const tokens = await tokenResponse.json();

    if (!tokenResponse.ok) {

      console.error(
        "Auth0 token exchange failed:",
        tokens
      );

      return res
        .status(500)
        .json(tokens);
    }

    // Store tokens in server-side session
    req.session.accessToken =
      tokens.access_token;

    req.session.idToken =
      tokens.id_token;

    req.session.refreshToken =
      tokens.refresh_token;

    console.log("[AUTH0 CALLBACK]");
    console.log("Authorization Code + PKCE exchange: SUCCESS");
    console.log(
      "Refresh token received:",
      Boolean(tokens.refresh_token)
    );
    console.log(
      "Access token expires in:",
      tokens.expires_in,
      "seconds"
    );
    console.log("Token values were not displayed.");

    // Remove temporary PKCE values
    delete req.session.codeVerifier;
    delete req.session.oauthState;

    res.redirect("/");

  } catch (error) {

    console.error(error);

    res
      .status(500)
      .send("OAuth callback failed.");

  }
});

// ----------------------------------------------------
// REFRESH TOKEN ROTATION AND REPLAY TEST
// ----------------------------------------------------

app.get("/test-refresh-rotation", async (req, res) => {
  try {
    const originalRefreshToken =
      req.session.refreshToken;

    if (!originalRefreshToken) {
      return res
        .status(401)
        .send(
          "No refresh token available. Log out and log in again first."
        );
    }

    console.log("\n" + "=".repeat(72));
    console.log(
      "SECURENOVA PROJECT 4 - AUTH0 REFRESH TOKEN ROTATION TEST"
    );
    console.log("=".repeat(72));
    console.log("Original refresh token available: YES");
    console.log("Token value displayed            : NO");

    // First exchange: this should succeed and rotate the token.
    const firstResponse = await fetch(
      `https://${AUTH0_DOMAIN}/oauth/token`,
      {
        method: "POST",

        headers: {
          "Content-Type": "application/json"
        },

        body: JSON.stringify({
          grant_type: "refresh_token",
          client_id: AUTH0_CLIENT_ID,
          client_secret: AUTH0_CLIENT_SECRET,
          refresh_token: originalRefreshToken
        })
      }
    );

    const firstResult =
      await firstResponse.json();

    console.log("\n[FIRST REFRESH-TOKEN EXCHANGE]");
    console.log(
      "HTTP status              :",
      firstResponse.status
    );
    console.log(
      "Exchange successful      :",
      firstResponse.ok
    );
    console.log(
      "New access token issued  :",
      Boolean(firstResult.access_token)
    );
    console.log(
      "New refresh token issued :",
      Boolean(firstResult.refresh_token)
    );

    if (!firstResponse.ok) {
      console.log(
        "Error:",
        firstResult.error || "unknown_error"
      );

      return res
        .status(500)
        .send("Initial refresh-token exchange failed.");
    }

    // Retain the new token for normal application use.
    req.session.refreshToken =
      firstResult.refresh_token;

    req.session.accessToken =
      firstResult.access_token;

    // Replay the old token after it has already been rotated.
    const replayResponse = await fetch(
      `https://${AUTH0_DOMAIN}/oauth/token`,
      {
        method: "POST",

        headers: {
          "Content-Type": "application/json"
        },

        body: JSON.stringify({
          grant_type: "refresh_token",
          client_id: AUTH0_CLIENT_ID,
          client_secret: AUTH0_CLIENT_SECRET,
          refresh_token: originalRefreshToken
        })
      }
    );

    const replayResult =
      await replayResponse.json();

    console.log("\n[OLD REFRESH-TOKEN REPLAY]");
    console.log(
      "HTTP status       :",
      replayResponse.status
    );
    console.log(
      "Replay successful :",
      replayResponse.ok
    );
    console.log(
      "Auth0 error       :",
      replayResult.error || "none"
    );
    console.log(
      "Error description :",
      replayResult.error_description ||
        "No description returned"
    );
    console.log(
      "Timestamp         :",
      new Date().toISOString()
    );

    console.log("\n[SECURITY RESULT]");

    if (
      !replayResponse.ok &&
      replayResult.error === "invalid_grant"
    ) {
      console.log(
        "PASS - Auth0 rejected reuse of the old refresh token."
      );
      console.log(
        "Refresh-token rotation and replay detection are working."
      );
    } else {
      console.log(
        "FAIL - Old refresh-token replay was not rejected as expected."
      );
    }

    console.log("=".repeat(72));

    res.send(`
      <h1>Refresh-token rotation test completed</h1>
      <p>Check the Codespace terminal for the security result.</p>
      <p>No token values were displayed.</p>
    `);
  } catch (error) {
    console.error(
      "Refresh-token rotation test failed:",
      error.message
    );

    res
      .status(500)
      .send("Refresh-token rotation test failed.");
  }
});

// ----------------------------------------------------
// VIEW ACCESS TOKEN
// ----------------------------------------------------

app.get("/token", (req, res) => {

  if (!req.session.accessToken) {

    return res
      .status(401)
      .send("Login first.");

  }

  try {

    const decoded =
      decodeJwt(req.session.accessToken);

    res.json({
      message:
        "Decoded Access Token",

      token: decoded
    });

  } catch {

    res
      .status(500)
      .send("Unable to decode token.");

  }
});

// ----------------------------------------------------
// USER-LEVEL API
// Requires: read
// ----------------------------------------------------

app.get("/api/read", (req, res) => {

  if (!req.session.accessToken) {

    return res.status(401).json({
      status: 401,
      error: "Unauthorized",
      message: "Authentication required."
    });

  }

  const token =
    decodeJwt(req.session.accessToken);

  const scopes =
    (token.scope || "").split(" ");

  if (!scopes.includes("read")) {

    return res.status(403).json({
      status: 403,
      error: "Forbidden",
      required_scope: "read"
    });

  }

  res.status(200).json({
    status: 200,
    result: "SUCCESS",
    message:
      "User-level SecureNova AI resource accessed.",
    granted_scope: token.scope
  });
});

// ----------------------------------------------------
// ADMIN API
// Requires: write
// ----------------------------------------------------

app.get("/api/admin", (req, res) => {

  if (!req.session.accessToken) {

    return res.status(401).json({
      status: 401,
      error: "Unauthorized",
      message: "Authentication required."
    });

  }

  const token =
    decodeJwt(req.session.accessToken);

  const scopes =
    (token.scope || "").split(" ");

  if (!scopes.includes("write")) {

    return res.status(403).json({
      status: 403,
      error: "Forbidden",
      message:
        "User-level token cannot access admin operation.",
      required_scope: "write",
      granted_scope: token.scope
    });

  }

  res.status(200).json({
    status: 200,
    result: "SUCCESS",
    message:
      "Admin-level SecureNova AI operation executed."
  });
});

// ----------------------------------------------------
// START SERVER
// ----------------------------------------------------

app.get("/chat", async (req, res) => {
  const authHeader = req.headers.authorization;

  if (!authHeader || !authHeader.startsWith("Bearer ")) {
    return res.status(401).json({
      status: 401,
      error: "Unauthorized",
      message: "Bearer token required."
    });
  }

  const token = authHeader.split(" ")[1];

  try {
    const { payload } = await jwtVerify(token, JWKS, {
      issuer: `https://${AUTH0_DOMAIN}/`,
      audience: AUTH0_AUDIENCE
    });

    return res.status(200).json({
      status: 200,
      result: "SUCCESS",
      message: "SecureNova AI chat endpoint accessed successfully.",
      subject: payload.sub
    });

  } catch (error) {
    return res.status(401).json({
      status: 401,
      error: "Unauthorized",
      message:
        error.code === "ERR_JWT_EXPIRED"
          ? "Token expired."
          : "Invalid access token."
    });
  }
});

app.listen(PORT || 3000, () => {

  console.log("");
  console.log("==========================================");
  console.log(" SecureNova AI Chat Service");
  console.log("==========================================");
  console.log(` Running on port: ${PORT || 3000}`);
  console.log(" OAuth Flow: Authorization Code + PKCE");
  console.log(` Audience: ${AUTH0_AUDIENCE}`);
  console.log("==========================================");
  console.log("");

});