import './index.css';
import UploadScreen from './Pages/UploadScrean'
import {Route, Routes} from 'react-router-dom'
import Summary from './Pages/Summary'
import RecapHeader from './components/RecapHeader'
import { useEffect } from 'react'
import { getOwner } from './axios/getOwner'
import {useRef, useState} from "react" 
import LoadingStatus from './components/LoadingStatus'

function App() {
    const [ownerLoaded, setOwnerLoaded] = useState(false);

    useEffect(() => {
        const initializeOwner = async () => {
            try {
                await getOwner()
                console.log("Owner received:", owner)
            } catch (error) {
                 console.error("Owner initialization failed:", error)
            } finally {
                setOwnerLoaded(true)
            }
        }
        initializeOwner()
    }, []) 

    if (!ownerLoaded) 
        return (<div><LoadingStatus/></div>); 
    
  return (
      <div className ='lg:h-screen w-screen flex flex-col lg:overflow-hidden text-white bg-linear-to-t from-slate-900 to-slate-950'>
          <RecapHeader/> 
        <div className = 'flex-1 min-h-0 w-full'>
          <Routes>
            <Route path="/" element={<UploadScreen/>} ></Route>
            <Route path="/Summary" element={<Summary/>}></Route>
          </Routes>
        </div>
      </div>
  )
}
export default App