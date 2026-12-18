/* The token the artist uses, locked with the team password — written by the
   Puzzle Directory's "Artist password" button through the GitHub API, so don't
   hand-edit it. AES-GCM with a key from PBKDF2 (SHA-256) of the password; only
   someone who knows the password can unlock it (Artist Studio does, when the
   password is typed into its token box). null until a password is set. */
const TEAM_TOKEN = {
 "salt": "PWej7b9fiDEMgEgQbjs1GQ==",
 "iv": "m7tCJNIkzcWOguJe",
 "iter": 310000,
 "data": "oWYo70O6/i5divCy+Guvyxn3BgfXCpPPImTt4sBB1ivhktkNif4ANxHzoJOx5fF4bRfQXqvRN60eIedR5QkR+CY0J6PZwuqDxT3eNOS5gMX4tk7j2TvYQlM9KvznkVoTJNgNQAoGvrlNThqsMw=="
};
