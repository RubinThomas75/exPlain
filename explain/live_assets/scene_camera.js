/* A process advances in one reading direction; the viewport follows the active beat. */
function sceneCamera(width, count, focus) {
  const columns=width>=520?3:width>=320?2:1;
  const gap=16;
  const cardWidth=Math.max(1,(width-gap*(columns-1))/columns);
  const step=cardWidth+gap;
  const trackWidth=count*cardWidth+Math.max(0,count-1)*gap;
  const offset=Math.min(Math.max(0,(focus-columns+1)*step),Math.max(0,trackWidth-width));
  return {columns,cardWidth,step,trackWidth,offset};
}
if(typeof module!=='undefined')module.exports={sceneCamera};
