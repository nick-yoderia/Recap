import {getMeetingTranscript} from '../axios/fetchMeetings'
import {getMeetingSummary} from '../axios/fetchMeetings'
import { useNavigate } from 'react-router-dom';

export default function RecapDisplayBox ({ meetings }){
    const navigate = useNavigate();
    const handleClick = async (id, title) => {
        try {          
            const transcript = await getMeetingTranscript(id);
            const summary = await getMeetingSummary(id); 
            navigate ('/Summary', 
              {state: 
                {meeting: 
                {id: id, title: title, summary: summary.summary, transcript: transcript.transcript},
                display: {content: summary.summary, title:'Summary'} 
                } 
              }
            )
        } catch (error) {
            console.error(error);
        } 
      };
    
    if (!meetings|| meetings.length ===  0){
           return (
                <div className="text-white bg-slate-900 border-[0.25px] border-white/20
                    hover:opacity-85 p-5 flex flex-col">
                    <div className="flex flex-row"> No recaps yet... </div>
                </div>
           )
    }
       
    return (
        <>
            { meetings.map((meeting) => (
                <div key={meeting.id} className="text-white bg-slate-900 border-[0.25px] border-white/20
                hover:opacity-85 p-5 flex flex-col "
                onClick={() => handleClick(meeting.id, meeting.title)}
                >
                    <div className="flex flex-row sm: text-lg"> { meeting.title } </div>
                </div>))
            }     
        </>
    )
}