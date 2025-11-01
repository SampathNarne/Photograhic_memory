let username = localStorage.getItem("username") || "";
let gameStarted = false;
let level = 0;
let gameSeq = [];
let userSeq = [];
let btns = ["box-one", "box-two", "box-three", "box-four"];
let h3 = document.querySelector("h3");

async function askUsername() {
  while (!username) {
    username = prompt("Enter your username:");
    if (!username) continue;

    const res = await fetch("http://127.0.0.1:5000/check-user", {
      method: "POST",
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username })
    });

    const data = await res.json();

    if (data.exists) {
      alert(`Welcome back, ${username}! Your highest score is ${data.high_score}`);
      localStorage.setItem("username", username);
      break;
    } else {
      let register = confirm("Username not found. Do you want to register?");
      if (register) {
        const registerRes = await fetch("http://127.0.0.1:5000/register", {
          method: "POST",
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ username })
        });

        if (registerRes.ok) {
          alert("Registration successful. Let's start!");
          localStorage.setItem("username", username);
          break;
        }
      } else {
        username = "";
      }
    }
  }
}

async function startGame() {
  await askUsername();
  level = 0;
  gameSeq = [];
  userSeq = [];
  gameStarted = true;
  levelUp();
}

document.addEventListener("keypress", async function () {
  if (!gameStarted) {
    await startGame();
  }
});

function flashBtn(btn) {
  btn.classList.add("flash");
  setTimeout(() => btn.classList.remove("flash"), 250);
}

function userFlashBtn(btn) {
  btn.classList.add("userflash");
  setTimeout(() => btn.classList.remove("userflash"), 250);
}

function levelUp() {
  userSeq = [];
  level++;
  h3.innerText = `Level ${level}`;
  let randomIdx = Math.floor(Math.random() * 4);
  let randColor = btns[randomIdx];
  let randBtn = document.querySelector(`#${randColor}`);
  gameSeq.push(randColor);
  flashBtn(randBtn);
}

function bgColor() {
  document.body.style.backgroundColor = `red`;
  setTimeout(() => (document.body.style.backgroundColor = `#fff`), 250);
}

async function ansCheck(idx) {
  if (userSeq[idx] === gameSeq[idx]) {
    if (userSeq.length === gameSeq.length) {
      setTimeout(levelUp, 1000);
    }
  } else {
    bgColor();
    h3.innerText = `Well played!\nGame Over. Your Score: ${level}\nPress any key to restart`;

    // Update score
    await fetch("http://127.0.0.1:5000/update-score", {
      method: "POST",
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, score: level })
    });

    // Fetch updated high score
    const updatedRes = await fetch("http://127.0.0.1:5000/check-user", {
      method: "POST",
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username })
    });

    const updatedData = await updatedRes.json();
    alert(`Game Over!\nYour score: ${level}\nYour highest score: ${updatedData.high_score}`);

    // Reset game state
    gameStarted = false;
    gameSeq = [];
    userSeq = [];
    level = 0;
  }
}

function btnPressed() {
  let btn = this;
  userFlashBtn(btn);
  let userBtn = btn.getAttribute("id");
  userSeq.push(userBtn);
  ansCheck(userSeq.length - 1);
}

let allBtns = document.querySelectorAll(".btn");
for (let btn of allBtns) {
  btn.addEventListener("click", btnPressed);
}
