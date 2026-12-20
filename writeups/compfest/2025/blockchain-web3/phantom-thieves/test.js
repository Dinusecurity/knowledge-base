const { ethers } = require("ethers");

const RPC_URL = "http://ctf.compfest.id:7401/50a484c8-6d1b-4f37-8e3e-25b83f4bc960";
const provider = new ethers.providers.JsonRpcProvider(RPC_URL);

async function test() {
    try {
        const block = await provider.getBlockNumber();
        console.log("Connected! Current block:", block);
    } catch (e) {
        console.error("Connection failed:", e);
    }
}

test();
