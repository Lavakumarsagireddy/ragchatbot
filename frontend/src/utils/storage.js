export const loadChats = () => {
  return JSON.parse(localStorage.getItem("rag_chats") || "[]");
};

export const saveChats = (chats) => {
  localStorage.setItem("rag_chats", JSON.stringify(chats));
};
