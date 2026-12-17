/* Illustrative sale model. The investment is settled separately from the success fee. */
window.RekoModel = {
  calculate(price, base, investment, fee) {
    const fees = price * fee / 100;
    const net = price - base - investment - fees;
    const ownerShare = Math.max(0, net) * 0.6;
    const rekoShare = Math.max(0, net) * 0.4;
    const owner = price - investment - fees - rekoShare;
    return { fees, net, ownerShare, rekoShare, owner };
  },
};
