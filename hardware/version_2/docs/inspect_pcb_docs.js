const boards = await eda.dmt_Board.getAllBoardsInfo();
const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
const cur = await eda.dmt_SelectControl.getCurrentDocumentInfo();
return { boards, pcbs, cur };
